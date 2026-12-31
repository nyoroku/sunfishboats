"""Public booking/planner endpoints + RBAC-protected Staff Lead Inbox, Quote Desk, and Commercial Dashboard."""
from decimal import Decimal
import json
import uuid

from django.contrib.admin.views.decorators import staff_member_required
from django.core.cache import cache
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DatabaseError
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.utils.decorators import method_decorator
from django.views import View

from apps.bookings.forms import AgencyQuoteRequestForm, PublicEnquiryForm
from apps.bookings.models import Enquiry, OutboxEvent, QuoteRevision
from apps.bookings.state_machine import (
    NoHoldGuardViolation,
    StaleVersionConflict,
    compute_commercial_metrics,
    confirm_reservation_atomic,
    create_authorized_hold,
    create_enquiry_atomic,
    create_quote_revision,
    dispatch_outbox_events,
    record_explicit_booking_consent,
    transition_enquiry_stage,
)
from apps.catalogue.models import Experience, PickupOffering
from apps.core.identity import build_whatsapp_url, feature_enabled


class PlanYourRideView(View):
    """Optional 3-step guided planner (/plan-your-ride/) — direct WhatsApp escape on every step, 0 mandatory contact."""

    def get(self, request):
        experiences = list(Experience.objects.published().prefetch_related('options__tariffs').order_by('order', 'code'))
        pickups = list(PickupOffering.objects.filter(is_active=True).order_by('order', 'name'))

        initial = {'submission_key': uuid.uuid4()}
        exp_slug = (request.GET.get('experience') or '').strip()
        selected_exp = None
        if exp_slug:
            selected_exp = next((e for e in experiences if e.slug == exp_slug or e.code == exp_slug), None)
            if selected_exp:
                initial['experience'] = selected_exp.pk
        if request.GET.get('date'):
            initial['preferred_date'] = request.GET.get('date')
        if request.GET.get('guests', '').isdigit():
            initial['adults'] = max(1, min(50, int(request.GET.get('guests'))))

        form = PublicEnquiryForm(initial=initial)
        return render(
            request,
            'bookings/plan_your_ride.html',
            {
                'experiences': experiences,
                'pickups': pickups,
                'selected_experience': selected_exp,
                'form': form,
                'guided_enabled': feature_enabled('GUIDED_PLANNER'),
            },
        )


class BookingRequestView(View):
    """POST /booking/request/ — CSRF, honeypot, rate-limit, idempotent replay/409 conflict, atomic outbox."""

    def _is_throttled(self, request) -> bool:
        ip = (request.META.get('REMOTE_ADDR') or 'local').strip()
        key = f'sf:book_req:{ip}'
        count = cache.get(key, 0)
        if count >= 25:
            return True
        cache.set(key, count + 1, timeout=60)
        return False

    def post(self, request):
        is_htmx = request.headers.get('HX-Request') == 'true'
        is_agency = request.POST.get('segment') == 'B2B_AGENCY'
        form_cls = AgencyQuoteRequestForm if is_agency else PublicEnquiryForm

        if self._is_throttled(request):
            resp = render(
                request,
                'bookings/partials/request_error.html' if is_htmx else 'bookings/plan_your_ride.html',
                {
                    'form': form_cls(request.POST),
                    'error_banner': 'Too many requests in a short time. Please wait a minute or chat with us directly on WhatsApp.',
                    'experiences': Experience.objects.published().order_by('order'),
                    'pickups': PickupOffering.objects.filter(is_active=True).order_by('order'),
                },
                status=429,
            )
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            return resp

        form = form_cls(request.POST)
        if not form.is_valid():
            tpl = 'bookings/partials/enquiry_form.html' if is_htmx else (
                'partners/agency_landing.html' if is_agency else 'bookings/plan_your_ride.html'
            )
            resp = render(
                request,
                tpl,
                {
                    'form': form,
                    'experiences': Experience.objects.published().order_by('order'),
                    'pickups': PickupOffering.objects.filter(is_active=True).order_by('order'),
                },
                status=422,
            )
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            patch_vary_headers(resp, ['HX-Request'])
            return resp

        try:
            enquiry, outcome, conflict_msg = create_enquiry_atomic(
                cleaned_data=form.cleaned_data,
                submission_key=form.cleaned_data.get('submission_key'),
                source_channel='WEB_AGENCY_FORM' if is_agency else 'WEB_FORM',
                attribution=getattr(request, 'sunfish_attribution', {}),
                landing_path=getattr(request, 'sunfish_landing_path', '/'),
                request_id=getattr(request, 'sunfish_request_id', ''),
                marketing_opt_in=bool(form.cleaned_data.get('consent_marketing')),
            )
        except DatabaseError:
            resp = render(
                request,
                'bookings/partials/request_error.html' if is_htmx else 'bookings/plan_your_ride.html',
                {
                    'form': form,
                    'error_banner': 'We could not save your web request right now. Your direct WhatsApp link below works immediately.',
                    'experiences': Experience.objects.published().order_by('order'),
                    'pickups': PickupOffering.objects.filter(is_active=True).order_by('order'),
                },
                status=503,
            )
            resp['Cache-Control'] = 'private, no-store'
            return resp

        if outcome == 'conflict':
            fresh_initial = {k: v for k, v in form.cleaned_data.items() if k != 'submission_key'}
            fresh_initial['submission_key'] = uuid.uuid4()
            resp = render(
                request,
                'bookings/partials/enquiry_form.html' if is_htmx else 'bookings/plan_your_ride.html',
                {
                    'form': form_cls(initial=fresh_initial),
                    'conflict_error': conflict_msg,
                    'experiences': Experience.objects.published().order_by('order'),
                    'pickups': PickupOffering.objects.filter(is_active=True).order_by('order'),
                },
                status=409,
            )
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            patch_vary_headers(resp, ['HX-Request'])
            return resp

        wa_url = build_whatsapp_url(
            experience_title=enquiry.experience.title if enquiry.experience else '',
            option_name=enquiry.option.name if enquiry.option else '',
            preferred_date=enquiry.preferred_date.isoformat() if enquiry.preferred_date else '',
            party_summary=enquiry.party_summary,
            pickup_name=enquiry.pickup.name if enquiry.pickup else enquiry.custom_pickup_note,
            reference=enquiry.reference,
            is_agency=(enquiry.segment == 'B2B_AGENCY'),
        )

        if is_htmx:
            resp = render(
                request,
                'bookings/partials/booking_receipt.html',
                {'enquiry': enquiry, 'whatsapp_url': wa_url, 'is_replay': (outcome == 'replay')},
                status=200,
            )
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            patch_vary_headers(resp, ['HX-Request'])
            return resp

        resp = HttpResponseRedirect(reverse('bookings:booking_status', kwargs={'token': enquiry.access_token}), status=303)
        resp['Cache-Control'] = 'private, no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp


class BookingStatusView(View):
    """GET /booking/<access_token>/ — high-entropy token prevents reference enumeration (fixes Vela IDOR)."""

    def get(self, request, token):
        enquiry = get_object_or_404(Enquiry.objects.select_related('experience', 'option', 'pickup', 'estimate_snapshot'), access_token=token)
        wa_url = build_whatsapp_url(
            experience_title=enquiry.experience.title if enquiry.experience else '',
            option_name=enquiry.option.name if enquiry.option else '',
            preferred_date=enquiry.preferred_date.isoformat() if enquiry.preferred_date else '',
            party_summary=enquiry.party_summary,
            pickup_name=enquiry.pickup.name if enquiry.pickup else enquiry.custom_pickup_note,
            reference=enquiry.reference,
            is_agency=(enquiry.segment == 'B2B_AGENCY'),
        )
        resp = render(
            request,
            'bookings/booking_status.html',
            {'enquiry': enquiry, 'whatsapp_url': wa_url, 'noindex_page': True},
        )
        resp['Cache-Control'] = 'private, no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp


class PrivateQuoteShareView(View):
    """P1-gated private, expiring, revocable quote view (private, no-store, noindex, zero internal notes)."""

    def get(self, request, share_token):
        if not feature_enabled('PARTNER_WORKSPACE') and not request.user.is_staff:
            raise Http404('Quote share links are not enabled.')
        quote = get_object_or_404(QuoteRevision.objects.select_related('enquiry').prefetch_related('lines'), share_token=share_token)
        if quote.share_link_revoked or quote.is_expired:
            raise Http404('This quotation link has expired or been revoked.')
        resp = render(
            request,
            'bookings/private_quote_view.html',
            {'quote': quote, 'shareable_text': quote.render_shareable_whatsapp_quote(), 'noindex_page': True},
        )
        resp['Cache-Control'] = 'private, no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp


# ---------------------------------------------------------------------------
# Protected Staff Lead Inbox, Quote Desk & Commercial Dashboard (RBAC)
# ---------------------------------------------------------------------------

def _require_perm(user, perm: str):
    if not (user.is_authenticated and user.is_staff and (user.is_superuser or user.has_perm(perm))):
        raise PermissionDenied(f'Missing required staff permission: {perm}')


@staff_member_required
def staff_inbox_view(request):
    _require_perm(request.user, 'bookings.view_enquiry')
    qs = Enquiry.objects.select_related('experience', 'option', 'partner_org').prefetch_related('quote_revisions', 'outbox_events')

    stage = (request.GET.get('stage') or '').strip()
    segment = (request.GET.get('segment') or '').strip()
    assigned = (request.GET.get('assigned_to') or '').strip()
    if stage:
        qs = qs.filter(stage=stage)
    if segment:
        qs = qs.filter(segment=segment)
    if assigned:
        qs = qs.filter(assigned_to__icontains=assigned)

    resp = render(
        request,
        'bookings/staff_inbox.html',
        {
            'enquiries': qs[:100],
            'stage_choices': Enquiry.STAGE_CHOICES,
            'segment_choices': Enquiry.SEGMENT_CHOICES,
            'current_stage': stage,
            'current_segment': segment,
            'metrics': compute_commercial_metrics(),
            'noindex_page': True,
        },
    )
    resp['Cache-Control'] = 'private, no-store'
    resp['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


@staff_member_required
def staff_enquiry_detail_view(request, enquiry_id):
    _require_perm(request.user, 'bookings.view_enquiry')
    enquiry = get_object_or_404(
        Enquiry.objects.select_related('experience', 'option', 'pickup', 'estimate_snapshot', 'partner_org')
        .prefetch_related('activities', 'quote_revisions__lines', 'follow_up_tasks', 'reservations', 'outbox_events'),
        pk=enquiry_id,
    )
    latest_quote = enquiry.quote_revisions.order_by('-revision_number').first()
    resp = render(
        request,
        'bookings/staff_enquiry_detail.html',
        {
            'enquiry': enquiry,
            'latest_quote': latest_quote,
            'shareable_quote_text': latest_quote.render_shareable_whatsapp_quote() if latest_quote else '',
            'stage_choices': Enquiry.STAGE_CHOICES,
            'lost_reasons': Enquiry.LOST_REASON_CHOICES,
            'noindex_page': True,
        },
    )
    resp['Cache-Control'] = 'private, no-store'
    resp['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


@staff_member_required
def staff_transition_view(request, enquiry_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    _require_perm(request.user, 'bookings.change_enquiry')
    enquiry = get_object_or_404(Enquiry, pk=enquiry_id)
    try:
        expected_v = int(request.POST.get('version', enquiry.version))
        updated = transition_enquiry_stage(
            enquiry,
            new_stage=request.POST.get('new_stage', enquiry.stage),
            expected_version=expected_v,
            actor=request.user.get_username(),
            note=(request.POST.get('note') or '').strip(),
            lost_reason=(request.POST.get('lost_reason') or '').strip(),
            mark_meaningful_reply=str(request.POST.get('mark_meaningful_reply') or '').lower() in ('1', 'true', 'on'),
            awaiting_party=request.POST.get('awaiting_party') or None,
        )
    except StaleVersionConflict as exc:
        return JsonResponse({'error': str(exc)}, status=409)
    except ValidationError as exc:
        return JsonResponse({'error': exc.messages[0] if hasattr(exc, 'messages') else str(exc)}, status=422)

    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'reference': updated.reference, 'stage': updated.stage, 'version': updated.version})
    return redirect('bookings:staff_enquiry_detail', enquiry_id=updated.pk)


@staff_member_required
def staff_create_quote_view(request, enquiry_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    _require_perm(request.user, 'bookings.issue_quote')
    enquiry = get_object_or_404(Enquiry, pk=enquiry_id)

    is_exception = str(request.POST.get('is_rate_exception') or '').lower() in ('1', 'true', 'on')
    if is_exception and not (request.user.is_superuser or request.user.has_perm('partners.approve_net_rate_exception')):
        raise PermissionDenied('Only Operations Manager / Admin can approve net rate exceptions.')

    lines_raw = request.POST.get('lines_json')
    if lines_raw:
        lines_spec = json.loads(lines_raw)
    else:
        lines_spec = [{
            'label': request.POST.get('operator_line_label') or (enquiry.experience.title if enquiry.experience else 'Lake Naivasha Private Boat Charter'),
            'amount': request.POST.get('operator_amount') or '0',
            'currency': request.POST.get('operator_currency') or enquiry.requested_currency,
            'unit_basis': request.POST.get('unit_basis') or 'whole boat',
            'recipient': 'SUNFISH',
            'payer': 'AGENCY' if enquiry.segment == 'B2B_AGENCY' else 'TRAVELLER',
            'status': 'INCLUDED',
        }]
        ext_amt = (request.POST.get('external_amount') or '').strip()
        if ext_amt:
            lines_spec.append({
                'label': request.POST.get('external_label') or 'Crescent Island Game Sanctuary Entry (separate)',
                'amount': ext_amt,
                'currency': request.POST.get('external_currency') or 'USD',
                'unit_basis': f'{enquiry.adults} adult(s)',
                'recipient': 'CRESCENT_ISLAND_SANCTUARY',
                'payer': 'TRAVELLER',
                'status': 'EXCLUDED_SEPARATE',
            })

    rev = create_quote_revision(
        enquiry,
        actor=request.user.get_username(),
        scope_summary=(request.POST.get('scope_summary') or 'Lake Naivasha private boat charter').strip(),
        lines_spec=lines_spec,
        boarding_point=(request.POST.get('boarding_point') or 'To be confirmed').strip(),
        return_point=(request.POST.get('return_point') or 'Same jetty').strip(),
        boating_minutes=int(request.POST.get('boating_minutes') or 60),
        walking_waiting_minutes=int(request.POST.get('walking_waiting_minutes') or 0),
        expected_elapsed_minutes=int(request.POST.get('expected_elapsed_minutes') or 60),
        candidate_datetime_note=(request.POST.get('candidate_datetime_note') or '').strip(),
        overtime_status=request.POST.get('overtime_status') or 'PENDING',
        overtime_terms=(request.POST.get('overtime_terms') or 'Pending confirmation — overtime rate not yet approved; not assumed free.').strip(),
        taxes_status=request.POST.get('taxes_status') or 'PENDING',
        jetty_fee_status=request.POST.get('jetty_fee_status') or 'PENDING',
        guide_status=request.POST.get('guide_status') or 'PENDING',
        is_rate_exception=is_exception,
        exception_approved_by=request.user.get_username() if is_exception else '',
        exception_reason=(request.POST.get('exception_reason') or '').strip(),
        issue_immediately=str(request.POST.get('issue_immediately') or '').lower() in ('1', 'true', 'on'),
    )
    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'revision_id': rev.pk, 'revision_number': rev.revision_number, 'status': rev.status})
    return redirect('bookings:staff_enquiry_detail', enquiry_id=enquiry.pk)


@staff_member_required
def staff_confirm_booking_view(request, enquiry_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    _require_perm(request.user, 'bookings.confirm_booking')
    enquiry = get_object_or_404(Enquiry, pk=enquiry_id)
    quote = get_object_or_404(QuoteRevision, pk=request.POST.get('quote_revision_id'), enquiry=enquiry)

    try:
        res = confirm_reservation_atomic(
            enquiry,
            quote_revision=quote,
            service_date=request.POST.get('service_date') or enquiry.preferred_date or timezone.localdate(),
            departure_slot=(request.POST.get('departure_slot') or '09:00').strip(),
            resource_label=(request.POST.get('resource_label') or 'Vessel-1').strip(),
            actor=request.user.get_username(),
        )
    except NoHoldGuardViolation as exc:
        return JsonResponse({'error': str(exc)}, status=403)
    except ValidationError as exc:
        return JsonResponse({'error': exc.messages[0] if hasattr(exc, 'messages') else str(exc)}, status=409)

    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'reservation_id': res.pk, 'state': res.state, 'amount': str(res.operator_confirmed_amount)})
    return redirect('bookings:staff_enquiry_detail', enquiry_id=enquiry.pk)


@staff_member_required
def staff_hold_booking_view(request, enquiry_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    _require_perm(request.user, 'bookings.create_inventory_hold')
    enquiry = get_object_or_404(Enquiry, pk=enquiry_id)
    quote = get_object_or_404(QuoteRevision, pk=request.POST.get('quote_revision_id'), enquiry=enquiry)
    try:
        hold = create_authorized_hold(
            enquiry,
            quote_revision=quote,
            service_date=request.POST.get('service_date') or enquiry.preferred_date or timezone.localdate(),
            departure_slot=(request.POST.get('departure_slot') or '09:00').strip(),
            resource_label=(request.POST.get('resource_label') or 'Vessel-1').strip(),
            actor=request.user.get_username(),
        )
    except PermissionDenied as exc:
        return JsonResponse({'error': str(exc)}, status=403)
    except ValidationError as exc:
        return JsonResponse({'error': exc.messages[0] if hasattr(exc, 'messages') else str(exc)}, status=409)

    return JsonResponse({'hold_id': hold.pk, 'state': hold.state, 'expires_at': hold.hold_expires_at.isoformat()})


@staff_member_required
def staff_dashboard_view(request):
    _require_perm(request.user, 'bookings.view_enquiry')
    metrics = compute_commercial_metrics()
    if request.headers.get('Accept') == 'application/json':
        resp = JsonResponse(metrics)
        resp['Cache-Control'] = 'private, no-store'
        return resp
    resp = render(request, 'bookings/staff_dashboard.html', {'metrics': metrics, 'noindex_page': True})
    resp['Cache-Control'] = 'private, no-store'
    resp['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


@staff_member_required
def staff_retry_outbox_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    _require_perm(request.user, 'bookings.change_enquiry')
    OutboxEvent.objects.filter(status__in=('RETRYING', 'DEAD_LETTER')).update(status='PENDING', next_retry_at=None)
    summary = dispatch_outbox_events()
    return JsonResponse(summary)
