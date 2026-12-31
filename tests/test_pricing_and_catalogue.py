"""Gates A03, A04, A05, B2B03: Single Authoritative PricingService & Tariff Governance Tests."""
from datetime import date, time, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.catalogue.models import DepartureWindowRule, Experience, ExperienceOption, PickupOffering
from apps.pricing.models import FXRate, FeeComponent, Tariff
from apps.pricing.service import PricingService


class PricingEngineAcceptanceTests(TestCase):
    def setUp(self):
        self.exp = Experience.objects.create(
            code='T-FIX',
            title='Synthetic Lake Safari Fixture',
            slug='synthetic-lake-safari-fixture',
            status='PUBLISHED',
            max_capacity=5,
            summary='Test fixture only',
            body='Test fixture only',
        )
        self.shared_opt = ExperienceOption.objects.create(
            experience=self.exp,
            code='shared',
            name='Shared Ride',
            mode='SHARED',
            pricing_unit='PER_PERSON',
            min_guests=2,
            max_guests=5,
            boating_minutes=60,
            expected_elapsed_minutes=60,
            status='APPROVED',
            is_active=True,
            order=1,
        )
        self.private_opt = ExperienceOption.objects.create(
            experience=self.exp,
            code='private',
            name='Private Boat',
            mode='PRIVATE',
            pricing_unit='PER_BOAT',
            min_guests=1,
            max_guests=5,
            boating_minutes=60,
            expected_elapsed_minutes=60,
            status='APPROVED',
            is_active=True,
            order=2,
        )
        self.fee_kes = FeeComponent.objects.create(
            stable_key='test_island_entry',
            provider_name='Test Sanctuary',
            service_name='Test Admission',
            recipient='CRESCENT_ISLAND_SANCTUARY',
            visitor_category='CITIZEN',
            currency='KES',
            adult_amount=Decimal('500.00'),
            child_amount=Decimal('250.00'),
            effective_from=date(2026, 1, 1),
            effective_until=date(2026, 12, 31),
            opening_time=time(8, 30),
            last_entry_time=time(16, 30),
            boarding_deadline=time(17, 45),
            last_verified_at=date(2026, 12, 31),
            approval_status='APPROVED',
            is_active=True,
        )
        self.fee_usd = FeeComponent.objects.create(
            stable_key='test_island_entry',
            provider_name='Test Sanctuary',
            service_name='Test Admission',
            recipient='CRESCENT_ISLAND_SANCTUARY',
            visitor_category='NON_RESIDENT',
            currency='USD',
            adult_amount=Decimal('33.00'),
            child_amount=Decimal('16.00'),
            effective_from=date(2026, 1, 1),
            effective_until=date(2026, 12, 31),
            last_verified_at=date(2026, 12, 31),
            approval_status='APPROVED',
            is_active=True,
        )
        self.shared_opt.fee_components.set([self.fee_kes, self.fee_usd])
        self.private_opt.fee_components.set([self.fee_kes, self.fee_usd])

        Tariff.objects.create(
            option=self.shared_opt,
            channel='PUBLIC_RETAIL',
            pricing_unit='PER_PERSON',
            currency='KES',
            amount=Decimal('1000.00'),
            child_amount=Decimal('500.00'),
            effective_from=date(2026, 1, 1),
            effective_until=date(2027, 12, 31),
            approval_status='APPROVED',
            is_active=True,
        )
        Tariff.objects.create(
            option=self.private_opt,
            channel='PUBLIC_RETAIL',
            pricing_unit='PER_BOAT',
            currency='KES',
            amount=Decimal('3500.00'),
            effective_from=date(2026, 1, 1),
            effective_until=date(2027, 12, 31),
            approval_status='APPROVED',
            is_active=True,
        )

    def test_A04_prd_section6_fixture_shared_vs_private_and_separate_admission(self):
        # 4 adults on 2026-12-31: shared = 4*1000 + 4*500 = 6000; private = 3500 + 2000 = 5500
        d = date(2026, 12, 31)
        shared = PricingService.evaluate(self.exp, option_code='shared', adults=4, visitor_category='CITIZEN', currency='KES', service_date=d)
        private = PricingService.evaluate(self.exp, option_code='private', adults=4, visitor_category='CITIZEN', currency='KES', service_date=d)

        self.assertEqual(shared.status, 'COMPLETE')
        self.assertEqual(shared.complete_total, Decimal('6000.00'))
        self.assertEqual(private.status, 'COMPLETE')
        self.assertEqual(private.complete_total, Decimal('5500.00'))
        self.assertEqual(private.subtotals_by_recipient['Sunfish Boat Rides Naivasha']['KES'], '3500.00')
        self.assertEqual(private.subtotals_by_recipient['Test Sanctuary']['KES'], '2000.00')
        self.assertEqual(private.recommended_option_code, 'private')

    def test_A05_expired_2026_fee_on_2027_date_returns_partial_not_misleading_total(self):
        res = PricingService.evaluate(
            self.exp,
            option_code='private',
            adults=4,
            visitor_category='CITIZEN',
            currency='KES',
            service_date=date(2027, 1, 15),
        )
        self.assertEqual(res.status, 'PARTIAL')
        self.assertIsNone(res.complete_total)
        self.assertEqual(res.subtotals_by_recipient['Sunfish Boat Rides Naivasha']['KES'], '3500.00')
        self.assertTrue(any('unverified or expired' in m for m in res.missing_items))

    def test_A05_mixed_currency_never_added_and_stale_fx_rejected(self):
        d = date(2026, 12, 31)
        # KES private boat (3500) + USD sanctuary (33*3 = 99) -> PARTIAL, separate currencies
        mixed = PricingService.evaluate(
            self.exp,
            option_code='private',
            adults=3,
            visitor_category='NON_RESIDENT',
            currency='KES',
            service_date=d,
        )
        self.assertEqual(mixed.status, 'PARTIAL')
        self.assertIsNone(mixed.complete_total)
        self.assertEqual(mixed.subtotals_by_currency['KES'], '3500.00')
        self.assertEqual(mixed.subtotals_by_currency['USD'], '99.00')

        # Stale FX cannot convert
        FXRate.objects.create(
            base_currency='USD',
            quote_currency='KES',
            multiplier=Decimal('130.000000'),
            source='Expired Test Feed',
            captured_at=timezone.now() - timedelta(days=3),
            expires_at=timezone.now() - timedelta(hours=1),
            is_active=True,
        )
        stale_fx = PricingService.evaluate(
            self.exp, option_code='private', adults=3, visitor_category='NON_RESIDENT',
            currency='KES', service_date=d, convert_indicative_fx=True,
        )
        self.assertEqual(stale_fx.status, 'PARTIAL')
        self.assertIsNone(stale_fx.complete_total)

        # Fresh FX creates clearly labeled indicative conversion
        FXRate.objects.create(
            base_currency='USD',
            quote_currency='KES',
            multiplier=Decimal('129.000000'),
            source='Fresh Test Feed',
            captured_at=timezone.now() - timedelta(minutes=5),
            expires_at=timezone.now() + timedelta(hours=4),
            is_active=True,
        )
        fresh_fx = PricingService.evaluate(
            self.exp, option_code='private', adults=3, visitor_category='NON_RESIDENT',
            currency='KES', service_date=d, convert_indicative_fx=True,
        )
        self.assertEqual(fresh_fx.status, 'COMPLETE')
        self.assertEqual(fresh_fx.complete_total, Decimal('3500.00') + Decimal('99.00') * Decimal('129.00'))
        self.assertTrue(any(ln.is_indicative_fx for ln in fresh_fx.lines))

    def test_A04_A05_capacity_infants_count_multi_boat_and_overlapping_tariff_rejected(self):
        # 4 adults + 2 free infants = 6 riders > capacity 5 -> manual review + planning_boats=2
        res = PricingService.evaluate(
            self.exp, option_code='private', adults=4, infants=2,
            visitor_category='CITIZEN', currency='KES', service_date=date(2026, 12, 31),
        )
        self.assertEqual(res.status, 'PARTIAL')
        self.assertEqual(res.planning_boats, 2)
        self.assertIsNone(res.complete_total)

        # Overlapping approved tariff raises ValidationError
        dup = Tariff(
            option=self.private_opt,
            channel='PUBLIC_RETAIL',
            pricing_unit='PER_BOAT',
            currency='KES',
            amount=Decimal('4000.00'),
            effective_from=date(2026, 6, 1),
            effective_until=date(2026, 12, 31),
            approval_status='APPROVED',
            is_active=True,
        )
        with self.assertRaises(ValidationError):
            dup.full_clean()

    def test_A05_time_cutoffs_and_duplicate_fee_key_deduplication(self):
        d = date(2026, 12, 31)
        # 16:15 start + 20m transit = 16:35 arrival > 16:30 last entry -> INVALID
        late = PricingService.evaluate(
            self.exp, option_code='private', adults=2, visitor_category='CITIZEN',
            currency='KES', service_date=d, requested_time='16:15',
        )
        self.assertEqual(late.status, 'INVALID')
        self.assertTrue(any('16:30' in e for e in late.errors))

        # Passing same fee key twice must never double-charge
        dedup = PricingService.evaluate(
            self.exp, option_code='private', adults=2, visitor_category='CITIZEN',
            currency='KES', service_date=d, requested_time='10:00',
            extra_fee_keys=['test_island_entry', 'test_island_entry'],
        )
        fee_lines = [ln for ln in dedup.lines if ln.stable_key == 'test_island_entry']
        self.assertEqual(len(fee_lines), 1)
