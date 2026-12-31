"""Transactional state machine enforcing idempotency, QUOTE_ONLY / NO_HOLD guards, outbox, SLA, and metrics."""
from datetime import timedelta
from decimal import Decimal
import hashlib
import json
import uuid
from typing import Optional, Tuple

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q, Sum
from django.utils import timezone

from apps.bookings.models import (
    DeliveryAttempt,
    Enquiry,
    EnquiryActivity,
    FollowUpTask,
    OutboxEvent,
    PaymentRecord,
    QuoteLine,
    QuoteRevision,
    ReservationHold,
)
from apps.core.identity import feature_enabled
from apps.core.models import AuditEvent, ConsentRecord
from apps.pricing.models import EstimateSnapshot
from apps.pricing.service import PricingService


class NoHoldGuardViolation(PermissionDenied):
    """Raised when any code path attempts to hold or reserve inventory on a QUOTE_ONLY / NO_HOLD enquiry."""


class StaleVersionConflict(ValidationError):
    """Raised when a concurrent staff update conflicts on optimistic version."""


def compute_enquiry_payload_hash(data: dict) -> str:
    canonical = {
        'segment': str(data.get('segment') or 'B2C'),
        'intent_type': str(data.get('intent_type') or 'BOOKING_REQUEST'),
        'contact_name': str(data.get('contact_name') or '').strip(),
        'contact_phone': str(data.get('contact_phone') or '').strip(),
        'contact_email': str(data.get('contact_email') or '').strip().lower(),
        'experience_id': getattr(data.get('experience'), 'pk', data.get('experience_id')),
        'option_id': getattr(data.get('option'), 'pk', data.get('option_id')),
        'pickup_id': getattr(data.get('pickup'), 'pk', data.get('pickup_id')),
        'preferred_date': str(data.get('preferred_date') or ''),
        'preferred_time_window': str(data.get('preferred_time_window') or '').strip(),
        'adults': int(data.get('adults') or 0),
        'children': int(data.get('children') or 0),
        'infants': int(data.get('infants') or 0),
        'visitor_category': str(data.get('visitor_category') or 'CITIZEN'),
        'requested_currency': str(data.get('requested_currency') or 'KES').upper(),
        'agency_name_raw': str(data.get('agency_name_raw') or '').strip(),
        'agent_reference': str(data.get('agent_reference') or '').strip(),
        'private_notes': str(data.get('private_notes') or '').strip(),
    }
    raw = json.dumps(canonical, sort_keys=True, ensure_ascii=True).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def create_enquiry_atomic(
    *,
    cleaned_data: dict,
    submission_key: Optional[uuid.UUID] = None,
    source_channel: str = 'WEB_FORM',
    attribution: Optional[dict] = None,
    landing_path: str = '',
    request_id: str = '',
    marketing_opt_in: bool = False,
) -> Tuple[Optional[Enquiry], str, Optional[str]]:
    """Atomically create Enquiry + ConsentRecord + EnquiryActivity + OutboxEvent.

    Outcomes:
      - ('created', None): new durable enquiry committed
      - ('replay', None): identical submission_key + payload_hash returns original reference
      - ('conflict', message): same submission_key with modified payload -> HTTP 409
    """
    sub_key = submission_key or uuid.uuid4()
    payload_hash = compute_enquiry_payload_hash(cleaned_data)
    attr = attribution or {}

    try:
        with transaction.atomic():
            existing = Enquiry.objects.select_for_update().filter(submission_key=sub_key).first()
            if existing:
                if existing.payload_hash == payload_hash:
                    return existing, 'replay', None
                return (
                    None,
                    'conflict',
                    'This submission key was already used for a different request. Please review and start a fresh request.',
                )

            intent_type = cleaned_data.get('intent_type') or 'BOOKING_REQUEST'
            hold_perm = 'DENIED' if intent_type == 'QUOTE_ONLY' else 'NOT_REQUESTED'

            experience = cleaned_data.get('experience')
            option = cleaned_data.get('option')
            pickup = cleaned_data.get('pickup')
            snapshot = None
            if experience is not None:
                evaluation = PricingService.evaluate(
                    experience,
                    option_code=option.code if option else None,
                    adults=int(cleaned_data.get('adults') or 2),
                    children=int(cleaned_data.get('children') or 0),
                    infants=int(cleaned_data.get('infants') or 0),
                    visitor_category=cleaned_data.get('visitor_category') or 'CITIZEN',
                    currency=cleaned_data.get('requested_currency') or 'KES',
                    service_date=cleaned_data.get('preferred_date'),
                    pickup=pickup,
                    channel='NET_AGENCY' if cleaned_data.get('segment') == 'B2B_AGENCY' else 'PUBLIC_RETAIL',
                    persist_snapshot=True,
                )
                if evaluation.snapshot_uuid:
                    snapshot = EstimateSnapshot.objects.filter(uuid=evaluation.snapshot_uuid).first()

            source_ev = 'unknown'
            if attr.get('utm_source'):
                source_ev = f"utm:{attr.get('utm_source')}/{attr.get('utm_medium', '')}".strip('/')
            elif source_channel.startswith('WEB_'):
                source_ev = f'website:{landing_path or "/"}'

            enquiry = Enquiry.objects.create(
                submission_key=sub_key,
                payload_hash=payload_hash,
                segment=cleaned_data.get('segment') or 'B2C',
                source_channel=source_channel,
                source_evidence=source_ev[:200],
                agency_name_raw=(cleaned_data.get('agency_name_raw') or '').strip(),
                agent_reference=(cleaned_data.get('agent_reference') or '').strip(),
                intent_type=intent_type,
                hold_permission=hold_perm,
                booking_permission='NOT_REQUESTED',
                contact_name=(cleaned_data.get('contact_name') or '').strip(),
                contact_phone=(cleaned_data.get('contact_phone') or '').strip(),
                contact_email=(cleaned_data.get('contact_email') or '').strip(),
                experience=experience,
                option=option,
                pickup=pickup,
                custom_pickup_note=(cleaned_data.get('custom_pickup_note') or '').strip(),
                preferred_date=cleaned_data.get('preferred_date'),
                preferred_time_window=(cleaned_data.get('preferred_time_window') or 'Morning').strip(),
                adults=int(cleaned_data.get('adults') or 2),
                children=int(cleaned_data.get('children') or 0),
                infants=int(cleaned_data.get('infants') or 0),
                visitor_category=cleaned_data.get('visitor_category') or 'CITIZEN',
                requested_currency=(cleaned_data.get('requested_currency') or 'KES').upper(),
                private_requested=bool(cleaned_data.get('private_requested', True)),
                itinerary_flags=cleaned_data.get('itinerary_flags') or {},
                private_notes=(cleaned_data.get('private_notes') or '').strip(),
                estimate_snapshot=snapshot,
                verified_inbound_at=timezone.now(),
                landing_path=landing_path[:200],
                utm_source=attr.get('utm_source', '')[:100],
                utm_medium=attr.get('utm_medium', '')[:100],
                utm_campaign=attr.get('utm_campaign', '')[:100],
                utm_content=attr.get('utm_content', '')[:100],
            )

            ConsentRecord.objects.create(
                purpose='ENQUIRY_REPLY',
                granted=True,
                source_channel=source_channel,
                subject_reference=enquiry.reference,
            )
            if marketing_opt_in:
                ConsentRecord.objects.create(
                    purpose='MARKETING_UPDATES',
                    granted=True,
                    source_channel=source_channel,
                    subject_reference=enquiry.reference,
                )

            EnquiryActivity.objects.create(
                enquiry=enquiry,
                kind='CREATED',
                actor='guest' if enquiry.segment == 'B2C' else 'agency',
                new_stage=enquiry.stage,
                summary=f'Durable enquiry created ({source_channel}); intent={intent_type}, hold_permission={hold_perm}. No boat reserved.',
            )

            OutboxEvent.objects.create(
                event_id=f'enquiry:{enquiry.reference}:created:email',
                enquiry=enquiry,
                event_type='enquiry_created',
                channel='email',
                payload_json={
                    'reference': enquiry.reference,
                    'segment': enquiry.segment,
                    'intent_type': enquiry.intent_type,
                    'experience': experience.title if experience else 'Custom',
                    'party': enquiry.party_summary,
                },
                status='PENDING',
            )

            AuditEvent.objects.create(
                actor='web_request',
                model_name='Enquiry',
                object_id=enquiry.reference,
                action='ENQUIRY_CREATED',
                request_id=request_id,
                after_data={'stage': enquiry.stage, 'intent_type': intent_type, 'hold_permission': hold_perm},
            )
            return enquiry, 'created', None
    except IntegrityError:
        existing = Enquiry.objects.filter(submission_key=sub_key).first()
        if existing:
            if existing.payload_hash == payload_hash:
                return existing, 'replay', None
            return None, 'conflict', 'This submission key was already used for a different request.'
        raise


def transition_enquiry_stage(
    enquiry: Enquiry,
    *,
    new_stage: str,
    expected_version: int,
    actor: str,
    actor_role: str = 'staff',
    note: str = '',
    lost_reason: str = '',
    mark_meaningful_reply: bool = False,
    awaiting_party: Optional[str] = None,
) -> Enquiry:
    """Version-safe stage transition with audit trail and automatic FollowUpTask suppression on closure."""
    with transaction.atomic():
        locked = Enquiry.objects.select_for_update().get(pk=enquiry.pk)
        if locked.version != expected_version:
            raise StaleVersionConflict('This enquiry was modified by another staff member. Refresh and try again.')
        if new_stage in ('LOST', 'CLOSED') and not lost_reason and not locked.lost_reason:
            raise ValidationError('A structured reason is required when marking an enquiry Lost or Closed.')

        prev = locked.stage
        now = timezone.now()
        locked.stage = new_stage
        locked.version += 1
        if lost_reason:
            locked.lost_reason = lost_reason
        if awaiting_party is not None:
            locked.awaiting_party = awaiting_party
        if not locked.acknowledged_at and new_stage != 'NEW':
            locked.acknowledged_at = now
        if mark_meaningful_reply and not locked.first_meaningful_reply_at:
            locked.first_meaningful_reply_at = now
        locked.save()

        EnquiryActivity.objects.create(
            enquiry=locked,
            kind='MEANINGFUL_REPLY' if mark_meaningful_reply else 'STAGE_CHANGE',
            actor=actor,
            previous_stage=prev,
            new_stage=new_stage,
            summary=note or f'Transitioned from {prev} to {new_stage}.',
        )
        AuditEvent.objects.create(
            actor=actor,
            actor_role=actor_role,
            model_name='Enquiry',
            object_id=locked.reference,
            action='STAGE_TRANSITION',
            reason=lost_reason or note[:200],
            before_data={'stage': prev, 'version': expected_version},
            after_data={'stage': new_stage, 'version': locked.version},
        )

        # Suppress open follow-ups on close/decline/conversion or no-contact
        if new_stage in ('CONVERTED', 'LOST', 'CLOSED') or locked.no_contact_requested:
            FollowUpTask.objects.filter(enquiry=locked, status='OPEN').update(
                status='SUPPRESSED',
                outcome_note=f'Auto-suppressed on {new_stage}',
            )
        return locked


def create_quote_revision(
    enquiry: Enquiry,
    *,
    actor: str,
    actor_role: str = 'booking_coordinator',
    scope_summary: str,
    lines_spec: list[dict],
    valid_hours: int = 72,
    boarding_point: str = 'To be confirmed',
    return_point: str = 'Same jetty',
    is_private: bool = True,
    boating_minutes: int = 60,
    walking_waiting_minutes: int = 0,
    expected_elapsed_minutes: int = 60,
    candidate_datetime_note: str = '',
    overtime_status: str = 'PENDING',
    overtime_terms: str = 'Pending confirmation — overtime rate not yet approved; not assumed free.',
    taxes_status: str = 'PENDING',
    jetty_fee_status: str = 'PENDING',
    guide_status: str = 'PENDING',
    is_rate_exception: bool = False,
    exception_approved_by: str = '',
    exception_reason: str = '',
    internal_margin_notes: str = '',
    issue_immediately: bool = False,
) -> QuoteRevision:
    """Create immutable versioned QuoteRevision + QuoteLines. NEVER reserves or holds inventory."""
    if is_rate_exception and not exception_approved_by:
        raise PermissionDenied('Exceptional net rates require an explicit authorized approver.')

    with transaction.atomic():
        locked = Enquiry.objects.select_for_update().get(pk=enquiry.pk)
        last_rev = locked.quote_revisions.order_by('-revision_number').first()
        next_num = (last_rev.revision_number + 1) if last_rev else 1

        # Supersede prior unaccepted issued quotes
        locked.quote_revisions.filter(status__in=('DRAFT', 'REVIEWED', 'ISSUED')).update(status='SUPERSEDED')

        now = timezone.now()
        rev = QuoteRevision.objects.create(
            enquiry=locked,
            revision_number=next_num,
            status='ISSUED' if issue_immediately else 'DRAFT',
            scope_summary=scope_summary,
            boarding_point=boarding_point,
            return_point=return_point,
            is_private=is_private,
            boating_minutes=boating_minutes,
            walking_waiting_minutes=walking_waiting_minutes,
            expected_elapsed_minutes=expected_elapsed_minutes,
            candidate_datetime_note=candidate_datetime_note,
            availability_observed_at=now if candidate_datetime_note else None,
            overtime_status=overtime_status,
            overtime_terms=overtime_terms,
            taxes_status=taxes_status,
            jetty_fee_status=jetty_fee_status,
            guide_status=guide_status,
            is_rate_exception=is_rate_exception,
            exception_approved_by=exception_approved_by,
            exception_reason=exception_reason,
            internal_margin_notes=internal_margin_notes,
            valid_until=now + timedelta(hours=valid_hours),
            issued_at=now if issue_immediately else None,
            issued_by=actor if issue_immediately else '',
            created_by=actor,
        )

        for item in lines_spec:
            QuoteLine.objects.create(
                quote=rev,
                label=item['label'],
                amount=Decimal(str(item.get('amount', '0'))),
                currency=str(item.get('currency', 'KES')).upper(),
                unit_basis=item.get('unit_basis', 'whole boat'),
                recipient=item.get('recipient', 'SUNFISH'),
                payer=item.get('payer', 'AGENCY' if locked.segment == 'B2B_AGENCY' else 'TRAVELLER'),
                mandatory=bool(item.get('mandatory', True)),
                status=item.get('status', 'INCLUDED'),
                fee_evidence=item.get('fee_evidence', ''),
            )

        if issue_immediately:
            locked.stage = 'AWAITING_DECISION' if locked.intent_type == 'QUOTE_ONLY' else 'QUOTED'
            locked.awaiting_party = 'AGENCY' if locked.segment == 'B2B_AGENCY' else 'GUEST'
            if not locked.first_meaningful_reply_at:
                locked.first_meaningful_reply_at = now
            if not locked.acknowledged_at:
                locked.acknowledged_at = now
            locked.save(update_fields=['stage', 'awaiting_party', 'first_meaningful_reply_at', 'acknowledged_at', 'updated_at'])

            # Default for QUOTE_ONLY / awaiting agency decision: internal review task ONLY (no unsolicited nudge)
            FollowUpTask.objects.get_or_create(
                dedupe_key=f'followup:{locked.reference}:rev{rev.revision_number}:internal',
                defaults={
                    'enquiry': locked,
                    'owner': locked.assigned_to or actor,
                    'due_at': now + timedelta(hours=24),
                    'kind': 'INTERNAL_REVIEW',
                    'purpose': f'Internal check on {locked.reference} Rev {rev.revision_number} (do not send unsolicited nudge).',
                },
            )

        EnquiryActivity.objects.create(
            enquiry=locked,
            kind='QUOTE_EVENT',
            actor=actor,
            summary=f'Quote Rev {rev.revision_number} {"issued" if issue_immediately else "drafted"} (no boat held or reserved).',
        )
        AuditEvent.objects.create(
            actor=actor,
            actor_role=actor_role,
            model_name='QuoteRevision',
            object_id=f'{locked.reference}-R{rev.revision_number}',
            action='QUOTE_ISSUED' if issue_immediately else 'QUOTE_DRAFTED',
            after_data={'status': rev.status, 'pending_items': rev.pending_items},
        )
        return rev


def record_explicit_booking_consent(
    enquiry: Enquiry,
    *,
    quote_revision: QuoteRevision,
    consent_evidence: str,
    actor: str,
    grant_hold: bool = False,
    grant_booking: bool = True,
) -> Enquiry:
    """Record a genuine, explicit later instruction from customer/agency changing QUOTE_ONLY / NO_HOLD."""
    if not consent_evidence or len(consent_evidence.strip()) < 8:
        raise ValidationError('Explicit dated customer/agency consent evidence is required.')
    if quote_revision.enquiry_id != enquiry.pk:
        raise ValidationError('Quote revision does not belong to this enquiry.')
    if quote_revision.status not in ('ISSUED', 'ACCEPTED') or quote_revision.is_expired:
        raise ValidationError('Only a current, non-expired issued quote can be accepted.')

    with transaction.atomic():
        locked = Enquiry.objects.select_for_update().get(pk=enquiry.pk)
        now = timezone.now()
        if grant_booking:
            locked.intent_type = 'BOOKING_REQUEST'
            locked.booking_permission = 'EXPLICITLY_GRANTED'
            locked.booking_consent_evidence = consent_evidence.strip()
            locked.booking_consent_at = now
            locked.booking_consent_actor = actor
        if grant_hold:
            locked.hold_permission = 'EXPLICITLY_GRANTED'
            locked.hold_consent_evidence = consent_evidence.strip()
            locked.hold_consent_at = now
            locked.hold_consent_actor = actor
        locked.version += 1
        locked.save()

        quote_revision.status = 'ACCEPTED'
        quote_revision.accepted_at = now
        quote_revision.acceptance_evidence = consent_evidence.strip()
        quote_revision.save(update_fields=['status', 'accepted_at', 'acceptance_evidence'])

        EnquiryActivity.objects.create(
            enquiry=locked,
            kind='CONSENT_CHANGE',
            actor=actor,
            summary=f'Explicit consent recorded for Rev {quote_revision.revision_number}: {consent_evidence.strip()}',
        )
        AuditEvent.objects.create(
            actor=actor,
            model_name='Enquiry',
            object_id=locked.reference,
            action='CONSENT_GRANTED',
            reason=consent_evidence.strip(),
            after_data={'booking_permission': locked.booking_permission, 'hold_permission': locked.hold_permission},
        )
        return locked


def _assert_not_no_hold_locked(enquiry: Enquiry, *, require_booking: bool = True, require_hold: bool = False):
    """Hard server-side guard — cannot be bypassed by UI or staff manual override."""
    if enquiry.intent_type == 'QUOTE_ONLY':
        raise NoHoldGuardViolation('Blocked: Enquiry is marked QUOTE_ONLY. Explicit later booking/hold consent is required.')
    if require_hold and enquiry.hold_permission != 'EXPLICITLY_GRANTED':
        raise NoHoldGuardViolation('Blocked: Explicit hold permission has not been granted (hold_permission != EXPLICITLY_GRANTED).')
    if require_booking and enquiry.booking_permission != 'EXPLICITLY_GRANTED':
        raise NoHoldGuardViolation('Blocked: Explicit booking consent has not been granted (booking_permission != EXPLICITLY_GRANTED).')


def create_authorized_hold(
    enquiry: Enquiry,
    *,
    quote_revision: QuoteRevision,
    service_date,
    departure_slot: str,
    resource_label: str,
    actor: str,
    hold_hours: int = 12,
) -> ReservationHold:
    """P1-gated atomic expiring hold. Subordinate to FF_CAPACITY_HOLDS AND server-side NO_HOLD guard."""
    if not feature_enabled('CAPACITY_HOLDS'):
        raise PermissionDenied('Inventory holds are disabled (FF_CAPACITY_HOLDS=False).')
    with transaction.atomic():
        locked = Enquiry.objects.select_for_update().get(pk=enquiry.pk)
        _assert_not_no_hold_locked(locked, require_booking=False, require_hold=True)
        if quote_revision.is_expired:
            raise ValidationError('Cannot hold against an expired quote revision.')

        try:
            hold = ReservationHold.objects.create(
                enquiry=locked,
                accepted_quote=quote_revision,
                state='HELD',
                service_date=service_date,
                departure_slot=departure_slot,
                resource_label=resource_label,
                hold_expires_at=timezone.now() + timedelta(hours=hold_hours),
                consent_evidence=locked.hold_consent_evidence,
                confirmed_by=actor,
            )
        except IntegrityError as exc:
            raise ValidationError(f'Resource {resource_label} is already allocated for {service_date} at {departure_slot}.') from exc

        AuditEvent.objects.create(
            actor=actor,
            model_name='ReservationHold',
            object_id=str(hold.pk),
            action='HOLD_CREATED',
            after_data={'enquiry': locked.reference, 'slot': departure_slot, 'expires': hold.hold_expires_at.isoformat()},
        )
        return hold


def confirm_reservation_atomic(
    enquiry: Enquiry,
    *,
    quote_revision: QuoteRevision,
    service_date,
    departure_slot: str,
    resource_label: str,
    actor: str,
    actor_role: str = 'operations_manager',
) -> ReservationHold:
    """Atomically confirm a reservation ONLY after explicit booking consent, accepted non-expired quote, and conflict check."""
    with transaction.atomic():
        locked = Enquiry.objects.select_for_update().get(pk=enquiry.pk)
        _assert_not_no_hold_locked(locked, require_booking=True, require_hold=False)

        if quote_revision.enquiry_id != locked.pk or quote_revision.status != 'ACCEPTED':
            raise ValidationError('Booking confirmation requires the latest explicitly ACCEPTED quote revision.')
        if quote_revision.is_expired:
            raise ValidationError('Accepted quote has expired; requote and reconfirm before booking.')

        # Compute Sunfish operator subtotal only (strictly excludes third-party sanctuary/park fees!)
        op_lines = list(quote_revision.lines.filter(recipient='SUNFISH').exclude(status='PENDING'))
        op_currency = op_lines[0].currency if op_lines else locked.requested_currency
        op_amount = sum((ln.amount for ln in op_lines if ln.currency == op_currency), Decimal('0.00'))

        # Release any existing expired holds for the same slot before checking conflict
        ReservationHold.objects.filter(
            service_date=service_date,
            departure_slot=departure_slot,
            resource_label=resource_label,
            state='HELD',
            hold_expires_at__lte=timezone.now(),
        ).update(state='EXPIRED_HOLD')

        try:
            reservation = ReservationHold.objects.create(
                enquiry=locked,
                accepted_quote=quote_revision,
                state='CONFIRMED',
                service_date=service_date,
                departure_slot=departure_slot,
                resource_label=resource_label,
                operator_confirmed_amount=op_amount,
                operator_currency=op_currency,
                consent_evidence=locked.booking_consent_evidence,
                confirmed_by=actor,
            )
        except IntegrityError as exc:
            raise ValidationError(
                f'Allocation conflict: {resource_label} is already confirmed/held for {service_date} at {departure_slot}.'
            ) from exc

        locked.stage = 'CONVERTED'
        locked.awaiting_party = 'NONE'
        locked.version += 1
        locked.save(update_fields=['stage', 'awaiting_party', 'version', 'updated_at'])

        FollowUpTask.objects.filter(enquiry=locked, status='OPEN').update(
            status='SUPPRESSED',
            outcome_note='Auto-suppressed upon confirmed reservation',
        )
        EnquiryActivity.objects.create(
            enquiry=locked,
            kind='RESERVATION_EVENT',
            actor=actor,
            new_stage='CONVERTED',
            summary=f'Reservation #{reservation.pk} confirmed for {service_date} {departure_slot} ({resource_label}); operator value {op_currency} {op_amount:,.2f}.',
        )
        AuditEvent.objects.create(
            actor=actor,
            actor_role=actor_role,
            model_name='ReservationHold',
            object_id=str(reservation.pk),
            action='RESERVATION_CONFIRMED',
            after_data={'enquiry': locked.reference, 'amount': str(op_amount), 'currency': op_currency},
        )
        return reservation


def dispatch_outbox_events(*, now=None, recipient_email: Optional[str] = None) -> dict:
    """Retryable outbox worker with 1m/5m/30m backoff and dead-letter review."""
    ref_now = now or timezone.now()
    to_addr = recipient_email or settings.SUNFISH_OPS_ALERT_EMAIL
    from_addr = settings.SUNFISH_EMAIL

    events = (
        OutboxEvent.objects.select_related('enquiry')
        .filter(status__in=('PENDING', 'RETRYING'))
        .filter(Q(next_retry_at__isnull=True) | Q(next_retry_at__lte=ref_now))
        .order_by('created_at', 'pk')
    )
    summary = {'delivered': 0, 'retrying': 0, 'dead_letter': 0}

    for ev in events:
        payload = ev.payload_json or {}
        subject = f'[Sunfish Ops | {ev.event_type}] {payload.get("reference", ev.event_id)}'
        body = (
            f'Event ID: {ev.event_id}\n'
            f'Reference: {payload.get("reference", "N/A")}\n'
            f'Segment: {payload.get("segment", "N/A")}\n'
            f'Intent: {payload.get("intent_type", "N/A")}\n'
            f'Experience: {payload.get("experience", "N/A")}\n'
            'Open the protected Sunfish Staff Inbox to review details and reply.'
        )
        try:
            send_mail(subject, body, from_addr, [to_addr], fail_silently=False)
            ev.record_success()
            DeliveryAttempt.objects.create(outbox_event=ev, succeeded=True, detail='Delivered via email')
            summary['delivered'] += 1
        except Exception as exc:
            ev.record_failure(str(exc))
            DeliveryAttempt.objects.create(outbox_event=ev, succeeded=False, detail=str(exc)[:500])
            if ev.status == 'DEAD_LETTER':
                summary['dead_letter'] += 1
            else:
                summary['retrying'] += 1

    return summary


def run_sla_escalation_check(*, now=None) -> dict:
    """Detect unacknowledged (>5m) & uncontacted (>15m) leads; emit deduplicated outbox alerts (never auto-marks contacted)."""
    ref_now = now or timezone.now()
    ack_cutoff = ref_now - timedelta(minutes=settings.SLA_ACK_ESCALATE_MINUTES)
    reply_cutoff = ref_now - timedelta(minutes=settings.SLA_FIRST_REPLY_ESCALATE_MINUTES)
    counts = {'ack_escalations': 0, 'reply_escalations': 0}

    unack = Enquiry.objects.filter(
        stage='NEW',
        acknowledged_at__isnull=True,
        sla_ack_escalated_at__isnull=True,
        created_at__lte=ack_cutoff,
    )
    for enq in unack:
        OutboxEvent.objects.get_or_create(
            event_id=f'sla_ack:{enq.reference}',
            defaults={
                'enquiry': enq,
                'event_type': 'sla_unacknowledged_5m',
                'payload_json': {'reference': enq.reference, 'segment': enq.segment, 'intent_type': enq.intent_type},
            },
        )
        enq.sla_ack_escalated_at = ref_now
        enq.save(update_fields=['sla_ack_escalated_at'])
        EnquiryActivity.objects.create(
            enquiry=enq, kind='SLA_ESCALATION', actor='sla_monitor',
            summary=f'Backup alert triggered: unacknowledged past {settings.SLA_ACK_ESCALATE_MINUTES}m.',
        )
        counts['ack_escalations'] += 1

    unreplied = Enquiry.objects.exclude(stage__in=('LOST', 'CLOSED', 'CONVERTED')).filter(
        first_meaningful_reply_at__isnull=True,
        sla_reply_escalated_at__isnull=True,
        created_at__lte=reply_cutoff,
    )
    for enq in unreplied:
        OutboxEvent.objects.get_or_create(
            event_id=f'sla_reply:{enq.reference}',
            defaults={
                'enquiry': enq,
                'event_type': 'sla_unreplied_15m',
                'payload_json': {'reference': enq.reference, 'segment': enq.segment, 'intent_type': enq.intent_type},
            },
        )
        enq.sla_reply_escalated_at = ref_now
        enq.save(update_fields=['sla_reply_escalated_at'])
        EnquiryActivity.objects.create(
            enquiry=enq, kind='SLA_ESCALATION', actor='sla_monitor',
            summary=f'Escalation triggered: no meaningful human reply past {settings.SLA_FIRST_REPLY_ESCALATE_MINUTES}m.',
        )
        counts['reply_escalations'] += 1

    return counts


def compute_commercial_metrics() -> dict:
    """Authoritative commercial reporting separating clicks, leads, active operator pipeline, confirmed bookings & settled revenue.

    - Pipeline sums ONLY the latest active issued quote's Sunfish operator lines per unique open enquiry (excludes third-party fees).
    - Confirmed value and settled revenue are tracked strictly separately by currency.
    - QUOTE_ONLY enquiries never contribute to bookings or revenue.
    """
    enquiries = Enquiry.objects.all()
    open_enquiries = enquiries.exclude(stage__in=('CONVERTED', 'LOST', 'CLOSED'))

    pipeline_by_currency: dict[str, Decimal] = {}
    third_party_context_by_currency: dict[str, Decimal] = {}
    latest_issued_quote_count = 0

    for enq in open_enquiries.prefetch_related('quote_revisions__lines'):
        latest = enq.quote_revisions.filter(status='ISSUED').order_by('-revision_number').first()
        if not latest:
            continue
        latest_issued_quote_count += 1
        for ln in latest.lines.exclude(status='PENDING'):
            if ln.recipient == 'SUNFISH':
                pipeline_by_currency[ln.currency] = pipeline_by_currency.get(ln.currency, Decimal('0')) + ln.amount
            else:
                third_party_context_by_currency[ln.currency] = third_party_context_by_currency.get(ln.currency, Decimal('0')) + ln.amount

    confirmed_qs = ReservationHold.objects.filter(state__in=('CONFIRMED', 'COMPLETED'))
    confirmed_by_currency = {
        row['operator_currency']: str(row['total'])
        for row in confirmed_qs.values('operator_currency').annotate(total=Sum('operator_confirmed_amount'))
    }
    settled_qs = PaymentRecord.objects.filter(state='SETTLED')
    settled_by_currency = {
        row['currency']: str(row['total'])
        for row in settled_qs.values('currency').annotate(total=Sum('amount'))
    }

    reply_durations = list(
        enquiries.filter(first_meaningful_reply_at__isnull=False)
        .annotate(dur=ExpressionWrapper(F('first_meaningful_reply_at') - F('created_at'), output_field=DurationField()))
        .values_list('dur', flat=True)
    )
    reply_minutes = sorted(round(d.total_seconds() / 60, 1) for d in reply_durations)
    median_reply = reply_minutes[len(reply_minutes) // 2] if reply_minutes else None
    p90_reply = reply_minutes[int(len(reply_minutes) * 0.9)] if reply_minutes else None

    return {
        'total_enquiries': enquiries.count(),
        'by_segment': dict(enquiries.values_list('segment').annotate(c=Count('id'))),
        'by_source_evidence': list(enquiries.values('source_evidence').annotate(c=Count('id')).order_by('-c')[:10]),
        'unanswered_count': open_enquiries.filter(first_meaningful_reply_at__isnull=True).count(),
        'dead_letter_alerts': OutboxEvent.objects.filter(status='DEAD_LETTER').count(),
        'latest_issued_quote_count': latest_issued_quote_count,
        'operator_pipeline_by_currency': {c: f'{v:.2f}' for c, v in pipeline_by_currency.items()},
        'third_party_fee_context_by_currency': {c: f'{v:.2f}' for c, v in third_party_context_by_currency.items()},
        'active_holds_count': ReservationHold.objects.filter(state='HELD').count(),
        'confirmed_bookings_count': confirmed_qs.count(),
        'confirmed_operator_value_by_currency': confirmed_by_currency,
        'settled_payments_count': settled_qs.count(),
        'settled_revenue_by_currency': settled_by_currency,
        'median_first_reply_minutes': median_reply,
        'p90_first_reply_minutes': p90_reply,
    }
