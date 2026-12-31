"""Single authoritative PricingService for B2C retail, B2B agency quotes, cards, estimator, and feeds.

Implements PRD v2.0 §§6, 6.1, 6.2 & Gates A04, A05, B2B02, B2B03:
- Decimal money quantized ROUND_HALF_UP to 0.01
- Never sums mixed currencies (KES + USD stay distinct subtotals)
- Stale/expired/overlapping tariffs or mandatory fees never produce a misleading COMPLETE total
- Deduplicates all fee components by stable_key
- Counts ALL riders (adults + children + infants + students) toward vessel passenger capacity
- Enforces departure window & Crescent Island cutoffs in Africa/Nairobi local time
"""
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
import math
from typing import Dict, List, Optional

from django.db.models import Q
from django.utils import timezone

from apps.catalogue.models import DepartureWindowRule, Experience, ExperienceOption, PickupOffering
from apps.pricing.models import EstimateSnapshot, FXRate, FeeComponent, Tariff

TWO_DP = Decimal('0.01')
PRICING_VERSION = 'sunfish-pricing-2.0'
DEFAULT_VESSEL_CAPACITY = 7

VISITOR_NORMALIZE = {
    'CITIZEN': 'CITIZEN',
    'KENYAN_CITIZEN': 'CITIZEN',
    'KENYA_CITIZEN': 'CITIZEN',
    'EA_CITIZEN': 'EA_CITIZEN',
    'EAST_AFRICA_CITIZEN': 'EA_CITIZEN',
    'RESIDENT': 'RESIDENT',
    'KENYA_RESIDENT': 'RESIDENT',
    'AFRICAN_CITIZEN': 'AFRICAN_CITIZEN',
    'NON_RESIDENT': 'NON_RESIDENT',
    'INTERNATIONAL': 'NON_RESIDENT',
    'STUDENT': 'STUDENT',
}


def quantize_money(amount: Decimal) -> Decimal:
    return Decimal(amount).quantize(TWO_DP, rounding=ROUND_HALF_UP)


def _parse_date(value) -> Optional[date]:
    if value in (None, ''):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        return None


def _parse_time(value) -> Optional[time]:
    if value in (None, ''):
        return None
    if isinstance(value, time):
        return value
    s = str(value).strip()
    for fmt in ('%H:%M', '%H:%M:%S'):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            continue
    return None


@dataclass
class LineItem:
    stable_key: str
    label: str
    recipient: str
    payer: str
    currency: str
    amount: Decimal
    unit_basis: str
    mandatory: bool = True
    included: bool = False
    is_indicative_fx: bool = False
    original_currency: str = ''
    original_amount: Optional[Decimal] = None
    fx_source: str = ''

    def to_dict(self) -> dict:
        data = {
            'stable_key': self.stable_key,
            'label': self.label,
            'recipient': self.recipient,
            'payer': self.payer,
            'currency': self.currency,
            'amount': str(quantize_money(self.amount)),
            'unit_basis': self.unit_basis,
            'mandatory': self.mandatory,
            'included': self.included,
            'is_indicative_fx': self.is_indicative_fx,
        }
        if self.is_indicative_fx:
            data['original_currency'] = self.original_currency
            data['original_amount'] = str(quantize_money(self.original_amount))
            data['fx_source'] = self.fx_source
        return data


@dataclass
class OptionComparisonItem:
    option_code: str
    option_name: str
    mode: str
    pricing_unit: str
    currency: str
    eligible: bool
    amount: Optional[Decimal] = None
    reason: str = ''

    def to_dict(self) -> dict:
        return {
            'option_code': self.option_code,
            'option_name': self.option_name,
            'mode': self.mode,
            'pricing_unit': self.pricing_unit,
            'currency': self.currency,
            'eligible': self.eligible,
            'amount': str(quantize_money(self.amount)) if self.amount is not None else None,
            'reason': self.reason,
        }


@dataclass
class PriceEvaluation:
    status: str  # COMPLETE | PARTIAL | QUOTE_REQUIRED | INVALID
    currency: str
    experience_code: str
    experience_title: str
    selected_option_code: Optional[str] = None
    recommended_option_code: Optional[str] = None
    is_tie: bool = False
    tied_options: List[str] = field(default_factory=list)
    comparisons: List[OptionComparisonItem] = field(default_factory=list)
    lines: List[LineItem] = field(default_factory=list)
    subtotals_by_recipient: Dict[str, Dict[str, str]] = field(default_factory=dict)
    subtotals_by_currency: Dict[str, str] = field(default_factory=dict)
    complete_total: Optional[Decimal] = None
    planning_boats: Optional[int] = None
    tariff_ids: List[int] = field(default_factory=list)
    fee_ids: List[int] = field(default_factory=list)
    missing_items: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    snapshot_uuid: Optional[str] = None

    @property
    def is_complete(self) -> bool:
        return self.status == 'COMPLETE' and self.complete_total is not None

    def to_dict(self) -> dict:
        return {
            'pricing_version': PRICING_VERSION,
            'status': self.status,
            'currency': self.currency,
            'experience_code': self.experience_code,
            'experience_title': self.experience_title,
            'selected_option_code': self.selected_option_code,
            'recommended_option_code': self.recommended_option_code,
            'is_tie': self.is_tie,
            'tied_options': list(self.tied_options),
            'comparisons': [c.to_dict() for c in self.comparisons],
            'lines': [ln.to_dict() for ln in self.lines],
            'subtotals_by_recipient': self.subtotals_by_recipient,
            'subtotals_by_currency': self.subtotals_by_currency,
            'complete_total': str(quantize_money(self.complete_total)) if self.complete_total is not None else None,
            'planning_boats': self.planning_boats,
            'missing_items': list(self.missing_items),
            'warnings': list(self.warnings),
            'errors': list(self.errors),
            'snapshot_uuid': self.snapshot_uuid,
        }


class PricingService:
    """Single authoritative domain service for all Sunfish pricing calculations."""

    @staticmethod
    def _find_unique_tariff(
        option: ExperienceOption,
        *,
        channel: str,
        currency: str,
        audience: str,
        service_date: date,
        partner_org=None,
    ) -> tuple[Optional[Tariff], Optional[str]]:
        base_qs = (
            Tariff.objects.filter(
                option=option,
                channel=channel,
                currency=currency,
                approval_status='APPROVED',
                is_active=True,
                effective_from__lte=service_date,
            )
            .filter(Q(effective_until__isnull=True) | Q(effective_until__gte=service_date))
        )

        # Partner-specific net tariff takes precedence for that partner only
        if channel == 'NET_AGENCY' and partner_org is not None:
            partner_matches = list(base_qs.filter(partner_org=partner_org))
            if len(partner_matches) > 1:
                return None, 'Overlapping partner net tariffs detected; manual review required.'
            if len(partner_matches) == 1:
                return partner_matches[0], None

        qs = base_qs.filter(partner_org__isnull=True)
        exact = list(qs.filter(audience_band=audience))
        candidates = exact if exact else list(qs.filter(audience_band='ALL'))
        if not candidates and option.mode == 'GROUP':
            candidates = list(qs.filter(audience_band='GROUP'))

        if len(candidates) > 1:
            return None, 'Overlapping active tariffs detected; manual quote required.'
        if len(candidates) == 0:
            return None, f'No approved {currency} tariff for {service_date.isoformat()}; request a quote.'
        return candidates[0], None

    @classmethod
    def evaluate(
        cls,
        experience: Experience,
        *,
        option_code: Optional[str] = None,
        adults: int = 2,
        children: int = 0,
        infants: int = 0,
        students: int = 0,
        visitor_category: str = 'CITIZEN',
        currency: str = 'KES',
        service_date=None,
        requested_time=None,
        pickup: Optional[PickupOffering] = None,
        extra_fee_keys: Optional[List[str]] = None,
        channel: str = 'PUBLIC_RETAIL',
        partner_org=None,
        convert_indicative_fx: bool = False,
        persist_snapshot: bool = False,
        now=None,
    ) -> PriceEvaluation:
        curr = (currency or 'KES').upper()
        result = PriceEvaluation(
            status='QUOTE_REQUIRED',
            currency=curr,
            experience_code=experience.code,
            experience_title=experience.title,
        )

        # 1. Input & local date validation
        if curr not in ('KES', 'USD'):
            result.status = 'INVALID'
            result.errors.append('Unsupported currency. Choose KES or USD.')
            return result

        for label, count in (('adults', adults), ('children', children), ('infants', infants), ('students', students)):
            if not isinstance(count, int) or count < 0:
                result.status = 'INVALID'
                result.errors.append(f'Invalid {label} count.')

        total_riders = (adults or 0) + (children or 0) + (infants or 0) + (students or 0)
        if total_riders < 1 or total_riders > 500:
            result.status = 'INVALID'
            result.errors.append('Party must include between 1 and 500 riders.')

        parsed_date = _parse_date(service_date) if service_date not in (None, '') else timezone.localdate()
        if service_date not in (None, '') and parsed_date is None:
            result.status = 'INVALID'
            result.errors.append('Invalid travel date; expected YYYY-MM-DD.')
        elif parsed_date and parsed_date < timezone.localdate():
            result.status = 'INVALID'
            result.errors.append('Travel date cannot be in the past (Africa/Nairobi local time).')

        parsed_time = _parse_time(requested_time) if requested_time not in (None, '') else None
        if requested_time not in (None, '') and parsed_time is None:
            result.status = 'INVALID'
            result.errors.append('Invalid time format; expected HH:MM.')

        if result.errors:
            return result

        norm_visitor = VISITOR_NORMALIZE.get((visitor_category or 'CITIZEN').upper(), 'CITIZEN')
        vessel_cap = experience.max_capacity or DEFAULT_VESSEL_CAPACITY
        if total_riders > vessel_cap:
            result.planning_boats = math.ceil(total_riders / vessel_cap)

        # 2. Evaluate all active options for comparable-unit selection
        active_options = list(experience.options.filter(is_active=True).order_by('order', 'pk'))
        if not active_options:
            result.status = 'QUOTE_REQUIRED'
            result.missing_items.append('No active options configured; request a custom quote.')
            return cls._finalize(result, persist_snapshot=persist_snapshot, inputs=locals())

        option_map = {opt.code: opt for opt in active_options}
        tariff_by_opt: Dict[str, Tariff] = {}
        comparisons: List[OptionComparisonItem] = []

        for opt in active_options:
            if opt.status != 'APPROVED' or opt.quote_only:
                comparisons.append(OptionComparisonItem(
                    opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False,
                    reason='Manual quote required pending operational confirmation.',
                ))
                continue
            if total_riders < opt.min_guests:
                comparisons.append(OptionComparisonItem(
                    opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False,
                    reason=f'Minimum {opt.min_guests} riders required for {opt.name}.',
                ))
                continue
            if opt.equipment_max_guests is not None and total_riders > opt.equipment_max_guests:
                comparisons.append(OptionComparisonItem(
                    opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False,
                    reason=f'Exceeds equipment limit ({opt.equipment_max_guests} riders with gear); manual review required.',
                ))
                continue
            if total_riders > opt.max_guests:
                comparisons.append(OptionComparisonItem(
                    opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False,
                    reason=f'Exceeds single-boat capacity ({opt.max_guests} riders including infants); multi-boat quote required.',
                ))
                continue

            tariff, err = cls._find_unique_tariff(
                opt,
                channel=channel,
                currency=curr,
                audience=norm_visitor if norm_visitor in ('CITIZEN', 'RESIDENT', 'NON_RESIDENT') else 'ALL',
                service_date=parsed_date,
                partner_org=partner_org,
            )
            if not tariff:
                comparisons.append(OptionComparisonItem(
                    opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False, reason=err or 'Quote required.',
                ))
                continue

            if tariff.pricing_unit == 'PER_PERSON':
                if children > 0 and tariff.child_amount is None:
                    comparisons.append(OptionComparisonItem(
                        opt.code, opt.name, opt.mode, opt.pricing_unit, curr, False,
                        reason='Child seat tariff requires confirmation; request a family quote.',
                    ))
                    continue
                paying_adults = adults + students
                amt = tariff.amount * Decimal(paying_adults) + (tariff.child_amount or Decimal('0')) * Decimal(children)
            else:
                # PER_BOAT or PER_PARTY charges once per approved vessel/party (never multiplied by pax!)
                amt = tariff.amount

            tariff_by_opt[opt.code] = tariff
            comparisons.append(OptionComparisonItem(
                opt.code, opt.name, opt.mode, tariff.pricing_unit, curr, True, amount=quantize_money(amt),
            ))

        result.comparisons = comparisons
        eligible = [c for c in comparisons if c.eligible and c.amount is not None]
        if eligible:
            min_amt = min(c.amount for c in eligible)
            tied = [c.option_code for c in eligible if c.amount == min_amt]
            result.is_tie = len(tied) > 1
            result.tied_options = tied
            result.recommended_option_code = tied[0]

        if option_code:
            if option_code not in option_map:
                result.status = 'INVALID'
                result.errors.append(f'Unknown or inactive option "{option_code}" for {experience.title}.')
                return result
            selected_comp = next(c for c in comparisons if c.option_code == option_code)
        elif result.recommended_option_code:
            selected_comp = next(c for c in comparisons if c.option_code == result.recommended_option_code)
        else:
            selected_comp = comparisons[0]

        result.selected_option_code = selected_comp.option_code
        selected_opt = option_map[selected_comp.option_code]

        # 3. Validate approved departure window rules
        if parsed_time is not None:
            windows = list(
                DepartureWindowRule.objects.filter(
                    experience=experience, status='APPROVED'
                ).filter(Q(option__isnull=True) | Q(option=selected_opt))
            )
            for w in windows:
                if w.earliest_start and parsed_time < w.earliest_start:
                    result.status = 'INVALID'
                    result.errors.append(f'Requested time {parsed_time.strftime("%H:%M")} is before earliest departure {w.earliest_start.strftime("%H:%M")}.')
                if w.latest_start and parsed_time > w.latest_start:
                    result.status = 'INVALID'
                    result.errors.append(f'Requested time {parsed_time.strftime("%H:%M")} exceeds latest departure {w.latest_start.strftime("%H:%M")}.')
                if w.latest_return:
                    est_return = datetime.combine(parsed_date, parsed_time) + timedelta(minutes=selected_opt.expected_elapsed_minutes)
                    if est_return > datetime.combine(parsed_date, w.latest_return):
                        result.status = 'INVALID'
                        result.errors.append(f'Expected return ({est_return.strftime("%H:%M")}) exceeds approved return limit {w.latest_return.strftime("%H:%M")}.')
            if result.errors:
                return result

        # 4. Build operator line item
        seen_keys = set()
        lines: List[LineItem] = []

        if selected_comp.eligible and selected_comp.amount is not None:
            t = tariff_by_opt[selected_comp.option_code]
            result.tariff_ids.append(t.pk)
            op_key = f'boat:{experience.code}:{selected_opt.code}'
            seen_keys.add(op_key)
            basis = {
                'PER_PERSON': f'per person ({adults + students} adult/student, {children} child)',
                'PER_BOAT': f'per boat (up to {selected_opt.max_guests} riders)',
                'PER_PARTY': 'per party package',
            }.get(t.pricing_unit, t.pricing_unit)
            lines.append(LineItem(
                stable_key=op_key,
                label=f'{experience.title} — {selected_opt.name}',
                recipient='Sunfish Boat Rides Naivasha',
                payer='AGENCY' if channel == 'NET_AGENCY' else 'TRAVELLER',
                currency=curr,
                amount=selected_comp.amount,
                unit_basis=basis,
                mandatory=True,
                included=True,
            ))
            if selected_opt.mode == 'SHARED':
                result.warnings.append('Shared departures are subject to minimum passenger confirmation on your date.')
        else:
            result.missing_items.append(selected_comp.reason or 'Boat tariff requires confirmation.')

        # Flag pending overtime transparently (§5.1 / §6.2)
        if selected_opt.waiting_minutes > 0 and selected_opt.overtime_policy_status != 'VERIFIED':
            result.warnings.append('Overtime rate beyond included waiting time is pending confirmation (not assumed free).')

        # 5. Deduplicated external & mandatory FeeComponents by stable_key
        required_keys = list(selected_opt.fee_components.values_list('stable_key', flat=True).distinct())
        for ek in (extra_fee_keys or []):
            ek = str(ek).strip()
            if ek and ek not in required_keys:
                required_keys.append(ek)

        for stable_key in required_keys:
            if stable_key in seen_keys:
                continue
            seen_keys.add(stable_key)

            fee_qs = (
                FeeComponent.objects.filter(
                    stable_key=stable_key,
                    approval_status='APPROVED',
                    is_active=True,
                )
                .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=parsed_date))
                .filter(Q(effective_until__isnull=True) | Q(effective_until__gte=parsed_date))
            )
            exact_fees = list(fee_qs.filter(visitor_category=norm_visitor))
            fee_candidates = exact_fees if exact_fees else list(fee_qs.filter(visitor_category='ALL'))

            if len(fee_candidates) != 1:
                result.missing_items.append(f'Mandatory external fee "{stable_key}" is unverified or expired for {parsed_date.isoformat()}; final total to be confirmed.')
                continue

            fee = fee_candidates[0]
            if not fee.last_verified_at:
                result.missing_items.append(f'{fee.provider_name} fee lacks a verification date.')
                continue

            # Check Crescent Island opening/last-entry/boarding cutoffs when time provided
            if parsed_time is not None and (fee.opening_time or fee.last_entry_time or fee.boarding_deadline):
                arrival_dt = datetime.combine(parsed_date, parsed_time) + timedelta(minutes=20)
                walk_mins = selected_opt.walking_minutes or 90
                board_dt = arrival_dt + timedelta(minutes=walk_mins)
                if fee.opening_time and arrival_dt.time() < fee.opening_time:
                    result.status = 'INVALID'
                    result.errors.append(f'{fee.provider_name} arrival ({arrival_dt.strftime("%H:%M")}) is before {fee.opening_time.strftime("%H:%M")} opening.')
                    return result
                if fee.last_entry_time and arrival_dt.time() > fee.last_entry_time:
                    result.status = 'INVALID'
                    result.errors.append(f'{fee.provider_name} arrival ({arrival_dt.strftime("%H:%M")}) misses {fee.last_entry_time.strftime("%H:%M")} last entry.')
                    return result
                if fee.boarding_deadline and board_dt.time() > fee.boarding_deadline:
                    result.status = 'INVALID'
                    result.errors.append(f'Return boarding ({board_dt.strftime("%H:%M")}) exceeds {fee.boarding_deadline.strftime("%H:%M")} deadline.')
                    return result

            if (adults > 0 and fee.adult_amount is None) or (children > 0 and fee.child_amount is None) or (students > 0 and fee.student_amount is None):
                result.missing_items.append(f'{fee.provider_name} fee missing for one or more visitor bands; final total to be confirmed.')
                continue

            fee_amt = (
                (fee.adult_amount or Decimal('0')) * Decimal(adults)
                + (fee.child_amount or Decimal('0')) * Decimal(children)
                + (fee.student_amount or Decimal('0')) * Decimal(students)
            )
            result.fee_ids.append(fee.pk)
            if fee.included_in_boat_rate:
                result.warnings.append(f'{fee.provider_name} — {fee.service_name} is already included in the boat rate (not charged twice).')
                continue

            lines.append(LineItem(
                stable_key=stable_key,
                label=f'{fee.provider_name} — {fee.service_name} ({fee.get_visitor_category_display()})',
                recipient=fee.provider_name,
                payer=fee.payer,
                currency=fee.currency,
                amount=quantize_money(fee_amt),
                unit_basis=f'{adults} adult(s), {children} child(ren)' + (f', {students} student(s)' if students else ''),
                mandatory=fee.mandatory,
                included=False,
            ))

        # 6. Hotel pickup supplement (if requested & verified)
        if pickup is not None:
            if pickup.status == 'DIRECT_JETTY_ON_REQUEST' and pickup.supplement_amount is not None and pickup.last_reviewed_at:
                if selected_opt.mode == 'GROUP' or (result.planning_boats and result.planning_boats > 1):
                    result.missing_items.append(f'Multi-boat positioning to {pickup.name} requires staff confirmation.')
                else:
                    lines.append(LineItem(
                        stable_key=f'pickup:{pickup.slug}',
                        label=f'Boat positioning — {pickup.name} (subject to shoreline & hotel approval)',
                        recipient='Sunfish Boat Rides Naivasha',
                        payer='AGENCY' if channel == 'NET_AGENCY' else 'TRAVELLER',
                        currency=pickup.supplement_currency,
                        amount=quantize_money(pickup.supplement_amount),
                        unit_basis='per boat',
                        mandatory=False,
                        included=False,
                    ))
            elif pickup.status == 'MEET_AT_LAUNCH':
                result.warnings.append(f'{pickup.name}: meet at our approved launch point (no boat positioning fee).')
            else:
                result.missing_items.append(f'Pickup / jetty access from {pickup.name} requires confirmation.')

        # 7. Optional indicative FX conversion (only with fresh non-expired FXRate)
        ref_now = now or timezone.now()
        final_lines: List[LineItem] = []
        for ln in lines:
            if convert_indicative_fx and ln.currency != curr:
                fx = (
                    FXRate.objects.filter(
                        base_currency=ln.currency,
                        quote_currency=curr,
                        is_active=True,
                        expires_at__gt=ref_now,
                    )
                    .order_by('-captured_at')
                    .first()
                )
                if fx:
                    conv_amt = quantize_money(ln.amount * fx.multiplier)
                    final_lines.append(LineItem(
                        stable_key=ln.stable_key,
                        label=ln.label,
                        recipient=ln.recipient,
                        payer=ln.payer,
                        currency=curr,
                        amount=conv_amt,
                        unit_basis=f'{ln.unit_basis} (indicative conversion via {fx.source})',
                        mandatory=ln.mandatory,
                        included=ln.included,
                        is_indicative_fx=True,
                        original_currency=ln.currency,
                        original_amount=ln.amount,
                        fx_source=fx.source,
                    ))
                    result.warnings.append(f'Indicative conversion applied from {ln.currency} using {fx.source} (expires {fx.expires_at.isoformat()}).')
                else:
                    result.missing_items.append(f'No active FX rate for {ln.currency} -> {curr}; showing separate currencies.')
                    final_lines.append(ln)
            else:
                final_lines.append(ln)

        result.lines = final_lines

        # 8. Separate subtotals strictly by recipient & currency (NEVER add KES + USD!)
        by_recipient: Dict[str, Dict[str, Decimal]] = {}
        by_currency: Dict[str, Decimal] = {}
        for ln in final_lines:
            by_recipient.setdefault(ln.recipient, {})
            by_recipient[ln.recipient][ln.currency] = by_recipient[ln.recipient].get(ln.currency, Decimal('0')) + ln.amount
            by_currency[ln.currency] = by_currency.get(ln.currency, Decimal('0')) + ln.amount

        result.subtotals_by_recipient = {
            rec: {c: str(quantize_money(val)) for c, val in c_map.items()}
            for rec, c_map in by_recipient.items()
        }
        result.subtotals_by_currency = {c: str(quantize_money(val)) for c, val in by_currency.items()}

        # 9. Final status determination
        if not final_lines:
            result.status = 'QUOTE_REQUIRED'
            result.complete_total = None
        elif result.missing_items:
            result.status = 'PARTIAL'
            result.complete_total = None
        elif len(by_currency) > 1:
            result.status = 'PARTIAL'
            result.complete_total = None
            result.warnings.append('Amounts in KES and USD are payable separately and are never summed into one total.')
        else:
            only_curr = next(iter(by_currency))
            result.status = 'COMPLETE'
            result.complete_total = quantize_money(by_currency[only_curr])

        return cls._finalize(
            result,
            persist_snapshot=persist_snapshot,
            inputs={
                'experience_code': experience.code,
                'option_code': result.selected_option_code,
                'adults': adults,
                'children': children,
                'infants': infants,
                'students': students,
                'visitor_category': norm_visitor,
                'currency': curr,
                'service_date': parsed_date.isoformat() if parsed_date else None,
                'requested_time': parsed_time.strftime('%H:%M') if parsed_time else None,
                'pickup': pickup.slug if pickup else None,
                'channel': channel,
            },
        )

    @staticmethod
    def _finalize(result: PriceEvaluation, *, persist_snapshot: bool, inputs: dict) -> PriceEvaluation:
        if persist_snapshot:
            snap = EstimateSnapshot.objects.create(
                pricing_version=PRICING_VERSION,
                status=result.status,
                inputs_json={k: v for k, v in inputs.items() if isinstance(v, (str, int, float, bool, type(None)))},
                tariff_ids=result.tariff_ids,
                fee_ids=result.fee_ids,
                lines_json=[ln.to_dict() for ln in result.lines],
                subtotals_by_recipient=result.subtotals_by_recipient,
                subtotals_by_currency=result.subtotals_by_currency,
                warnings_json=result.warnings,
                missing_items_json=result.missing_items,
                expires_at=timezone.now() + timedelta(hours=24),
            )
            result.snapshot_uuid = str(snap.uuid)
        return result
