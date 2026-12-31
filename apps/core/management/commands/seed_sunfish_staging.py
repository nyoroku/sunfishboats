"""Idempotent synthetic staging seed command for Sunfish Boat Rides Naivasha.

NEVER seeds real Nova/Vela customers, contacts, reviews, or unapproved production rates.
All staging rates are clearly marked synthetic for pre-launch verification & UX testing only.
"""
from datetime import date, time
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.catalogue.models import (
    DepartureWindowRule, Experience, ExperienceDetail, ExperienceFAQ,
    ExperienceOption, GBPService, ItineraryStep, PickupOffering,
)
from apps.core.models import BusinessProfile, LaunchPoint
from apps.editorial.models import ArticleSource, Captain, EditorialArticle, FAQ
from apps.pricing.models import FeeComponent, Tariff


class Command(BaseCommand):
    help = 'Seed safe synthetic staging data for Sunfish Boat Rides Naivasha (zero sister-brand data).'

    def handle(self, *args, **options):
        today = timezone.localdate()

        # 1. BusinessProfile & LaunchPoint (staging synthetic placeholder)
        profile = BusinessProfile.get_solo()
        profile.departure_hours = 'Daily 06:30 – 18:00 EAT (subject to weather)'
        profile.office_hours = 'Daily 06:30 – 19:00 EAT'
        profile.save()

        LaunchPoint.objects.update_or_create(
            slug='lake-naivasha-main-launch',
            defaults={
                'name': 'Lake Naivasha Main Boarding Jetty (Confirmed on Enquiry)',
                'directions_summary': 'Located along Moi South Lake Road, Naivasha. Exact jetty pin and parking instructions are shared directly when your boat ride is confirmed.',
                'maps_url': 'https://maps.google.com/?q=Lake+Naivasha+Kenya',
                'is_primary': True,
                'status': 'DRAFT',
            },
        )

        # 2. Captains (Peter & James — owner confirmed names; credentials blank until verified)
        peter, _ = Captain.objects.update_or_create(
            slug='captain-peter',
            defaults={
                'name': 'Captain Peter',
                'display_name': 'Captain Peter',
                'role_title': 'Lead Lake Safari & Crescent Island Captain',
                'bio': 'Captain Peter guides wildlife cruises, Crescent Island crossings, and family outings across Lake Naivasha with calm water pacing and attentive safety briefings.',
                'languages': 'English, Swahili',
                'route_specialties': 'Hippo channels, Crescent Island crossings, family & private lake cruises',
                'photo_key': 'jetty',
                'verification_evidence': 'Captain name confirmed by Sunfish product owner (31 Dec 2026); portrait & credentials pending owner upload.',
                'verified_at': today,
                'order': 1,
                'is_active': True,
            },
        )
        james, _ = Captain.objects.update_or_create(
            slug='captain-james',
            defaults={
                'name': 'Captain James',
                'display_name': 'Captain James',
                'role_title': 'Senior Wildlife, Birding & Sunset Captain',
                'bio': 'Captain James leads early-morning birdwatching, golden-hour sunset rides, and photography charters along the quiet papyrus bays of Lake Naivasha.',
                'languages': 'English, Swahili',
                'route_specialties': 'African fish eagle territories, sunrise photography, sunset lake cruises',
                'photo_key': 'shoreline',
                'verification_evidence': 'Captain name confirmed by Sunfish product owner (31 Dec 2026); portrait & credentials pending owner upload.',
                'verified_at': today,
                'order': 2,
                'is_active': True,
            },
        )

        # 3. External Fee Components (2026 expired reference + clearly marked synthetic staging test 2027)
        ci_citizen, _ = FeeComponent.objects.update_or_create(
            stable_key='crescent_island_entry',
            visitor_category='CITIZEN',
            defaults={
                'provider_name': 'Crescent Island Game Sanctuary',
                'service_name': 'Sanctuary Walking Entry (Staging Fixture — Reverify 2027)',
                'recipient': 'CRESCENT_ISLAND_SANCTUARY',
                'payer': 'TRAVELLER',
                'currency': 'KES',
                'adult_amount': Decimal('800.00'),
                'child_amount': Decimal('400.00'),
                'effective_from': date(2026, 1, 1),
                'effective_until': date(2027, 12, 31),
                'opening_time': time(8, 30),
                'last_entry_time': time(16, 30),
                'boarding_deadline': time(17, 45),
                'source_url': 'https://www.crescentisland.co/',
                'last_verified_at': today,
                'approval_status': 'APPROVED',
                'is_active': True,
                'notes': 'Staging fixture only — confirm official 2027 Crescent Island tariff before production launch.',
            },
        )
        ci_resident, _ = FeeComponent.objects.update_or_create(
            stable_key='crescent_island_entry',
            visitor_category='RESIDENT',
            defaults={
                'provider_name': 'Crescent Island Game Sanctuary',
                'service_name': 'Sanctuary Walking Entry (Staging Fixture — Reverify 2027)',
                'recipient': 'CRESCENT_ISLAND_SANCTUARY',
                'payer': 'TRAVELLER',
                'currency': 'KES',
                'adult_amount': Decimal('1100.00'),
                'child_amount': Decimal('550.00'),
                'effective_from': date(2026, 1, 1),
                'effective_until': date(2027, 12, 31),
                'opening_time': time(8, 30),
                'last_entry_time': time(16, 30),
                'boarding_deadline': time(17, 45),
                'source_url': 'https://www.crescentisland.co/',
                'last_verified_at': today,
                'approval_status': 'APPROVED',
                'is_active': True,
            },
        )
        ci_nonres, _ = FeeComponent.objects.update_or_create(
            stable_key='crescent_island_entry',
            visitor_category='NON_RESIDENT',
            defaults={
                'provider_name': 'Crescent Island Game Sanctuary',
                'service_name': 'Sanctuary Walking Entry (Staging Fixture — Reverify 2027)',
                'recipient': 'CRESCENT_ISLAND_SANCTUARY',
                'payer': 'TRAVELLER',
                'currency': 'USD',
                'adult_amount': Decimal('33.00'),
                'child_amount': Decimal('16.00'),
                'effective_from': date(2026, 1, 1),
                'effective_until': date(2027, 12, 31),
                'opening_time': time(8, 30),
                'last_entry_time': time(16, 30),
                'boarding_deadline': time(17, 45),
                'source_url': 'https://www.crescentisland.co/',
                'last_verified_at': today,
                'approval_status': 'APPROVED',
                'is_active': True,
            },
        )

        # 4. Normalized Sunfish Experiences (S01..S14)
        exp_specs = [
            {
                'code': 'S01', 'slug': 'classic-lake-naivasha-boat-ride', 'title': 'Classic Lake Naivasha Boat Ride',
                'short_card_title': 'Classic Lake Safari', 'category': 'wildlife', 'status': 'PUBLISHED',
                'is_featured_on_home': True, 'order': 1, 'duration_min': 60, 'duration_max': 60, 'cap': 7,
                'photo': 'hippos', 'gallery': 'hippos,fish-eagles,pelican,shoreline',
                'summary': 'A signature one-hour boat safari to spot hippos, pelicans, fish eagles and lush papyrus channels along Lake Naivasha.',
                'direct_answer': 'The Classic Lake Naivasha Boat Ride is a 60-minute guided cruise past resident hippo pods and waterbird habitats, available as a private whole-boat charter or shared seat subject to minimum riders.',
                'options': [
                    ('shared', 'Shared Seat (60 min)', 'SHARED', 'PER_PERSON', 2, 7, None, 60, 0, 0, 60, False, Decimal('2000.00'), Decimal('1000.00')),
                    ('private', 'Private Whole Boat (60 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 60, 0, 0, 60, False, Decimal('5000.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S04', 'slug': 'crescent-island-boat-and-walking-safari', 'title': 'Boat Ride and Crescent Island Walking Safari',
                'short_card_title': 'Crescent Island Escape', 'category': 'crescent-island', 'status': 'PUBLISHED',
                'is_featured_on_home': True, 'order': 2, 'duration_min': 150, 'duration_max': 180, 'cap': 7,
                'photo': 'giraffes', 'gallery': 'giraffes,zebras,waterbuck,hippos',
                'summary': 'Combine a private Lake Naivasha wildlife cruise with landing at Crescent Island Game Sanctuary for an unhurried walk among giraffes and zebras.',
                'direct_answer': 'This combined private experience pairs 60 minutes of scenic lake boating (including transfers) with 120 minutes of walking and waiting at Crescent Island Game Sanctuary, returning to the same jetty. Sanctuary admission is payable separately.',
                'options': [
                    ('private_combined', 'Private Scenic Cruise + Crescent Island Walk & Wait', 'PRIVATE', 'PER_BOAT', 1, 7, None, 60, 120, 120, 180, True, Decimal('7500.00'), None),
                ],
                'fees': [ci_citizen, ci_resident, ci_nonres],
            },
            {
                'code': 'S06', 'slug': 'sunset-boat-ride', 'title': 'Sunset Boat Ride on Lake Naivasha',
                'short_card_title': 'Sunset Boat Ride', 'category': 'sunrise-sunset', 'status': 'PUBLISHED',
                'is_featured_on_home': True, 'order': 3, 'duration_min': 60, 'duration_max': 90, 'cap': 7,
                'photo': 'sunset', 'gallery': 'sunset,shoreline,hippos,pelican',
                'summary': 'A golden-hour evening cruise across Lake Naivasha timed for warm Rift Valley light, waterbirds returning to roost, and safe dusk return.',
                'direct_answer': 'Enjoy a 60 to 90-minute late-afternoon boat cruise timed around Rift Valley sunset light and safe daylight return rules. Departures adjust if afternoon lake winds rise.',
                'options': [
                    ('private_sunset', 'Private Sunset Boat (75 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 75, 0, 0, 75, False, Decimal('6000.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S07', 'slug': 'private-lake-naivasha-boat-safari', 'title': 'Private Lake Naivasha Boat Safari',
                'short_card_title': 'Private Boat Safari', 'category': 'private-family', 'status': 'PUBLISHED',
                'is_featured_on_home': True, 'order': 4, 'duration_min': 60, 'duration_max': 120, 'cap': 7,
                'photo': 'shoreline', 'gallery': 'shoreline,hippos,fish-eagle-flight,sunset',
                'summary': 'An exclusive boat paced entirely for your couple, family or small group—ideal for flexible wildlife pauses and custom routes.',
                'direct_answer': 'Charter a private whole boat for up to 7 riders with your own local captain. Choose 60, 90, or 120 minutes on the water with no shared passengers.',
                'options': [
                    ('private_90', 'Private Boat Safari (90 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 90, 0, 0, 90, False, Decimal('6500.00'), None),
                    ('private_120', 'Extended Private Boat Safari (120 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 120, 0, 0, 120, False, Decimal('8000.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S02', 'slug': 'hippo-and-wildlife-boat-safari', 'title': 'Hippo and Wildlife Boat Safari',
                'short_card_title': 'Hippo & Wildlife Safari', 'category': 'wildlife', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 5, 'duration_min': 90, 'duration_max': 90, 'cap': 7,
                'photo': 'hippo-shore', 'gallery': 'hippo-shore,hippo-calf,hippos-grazing,fish-eagles',
                'summary': 'An extended 90-minute wildlife cruise exploring deeper hippo pools, submerged acacia groves, and active shoreline feeders.',
                'direct_answer': 'Spend 90 unhurried minutes following Lake Naivasha’s quieter bays with a local captain who maintains respectful wildlife viewing distances.',
                'options': [
                    ('private_wildlife', 'Private Wildlife Boat (90 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 90, 0, 0, 90, False, Decimal('6500.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S03', 'slug': 'crescent-island-boat-transfer', 'title': 'Crescent Island Return Boat Transfer',
                'short_card_title': 'Crescent Island Transfer', 'category': 'crescent-island', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 6, 'duration_min': 90, 'duration_max': 150, 'cap': 7,
                'photo': 'zebras', 'gallery': 'zebras,zebra-pair,giraffes,jetty',
                'summary': 'Direct outbound and same-jetty return boat transfer to Crescent Island Game Sanctuary with a clear waiting window during your walk.',
                'direct_answer': 'A practical direct boat crossing to Crescent Island and back to the same jetty, including up to 90 minutes of waiting time while you walk. Sanctuary entry fees are separate.',
                'options': [
                    ('transfer_wait', 'Private Return Transfer + 90 min Wait', 'PRIVATE', 'PER_BOAT', 1, 7, None, 30, 90, 90, 120, True, Decimal('5500.00'), None),
                ],
                'fees': [ci_citizen, ci_resident, ci_nonres],
            },
            {
                'code': 'S05', 'slug': 'sunrise-boat-ride', 'title': 'Sunrise Boat Ride on Lake Naivasha',
                'short_card_title': 'Sunrise Boat Ride', 'category': 'sunrise-sunset', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 7, 'duration_min': 60, 'duration_max': 90, 'cap': 7,
                'photo': 'pelican', 'gallery': 'pelican,shoreline,fish-eagle-flight',
                'summary': 'Early morning launch across mirror-calm water as mist lifts off the Rift Valley hills and waterbirds begin feeding.',
                'direct_answer': 'Launch early (06:30–08:30 EAT, weather permitting) for the calmest lake conditions, soft sunrise light, and active morning birdlife.',
                'options': [
                    ('private_sunrise', 'Private Sunrise Boat (75 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 75, 0, 0, 75, False, Decimal('6000.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S08', 'slug': 'family-boat-ride', 'title': 'Family Boat Ride on Lake Naivasha',
                'short_card_title': 'Family Boat Ride', 'category': 'private-family', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 8, 'duration_min': 60, 'duration_max': 90, 'cap': 7,
                'photo': 'hippo-calf', 'gallery': 'hippo-calf,giraffes,pelican',
                'summary': 'Calm morning pacing, fitted child-size life jackets, and engaging wildlife spotting tailored for parents and children.',
                'direct_answer': 'A private family-paced boat ride with child life jackets fitted before boarding. All passengers including infants count toward vessel capacity.',
                'options': [
                    ('family_private', 'Private Family Boat (75 min)', 'PRIVATE', 'PER_BOAT', 1, 7, None, 75, 0, 0, 75, False, Decimal('5500.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S10', 'slug': 'birdwatching-and-photography-boat-safari', 'title': 'Birdwatching and Photography Boat Safari',
                'short_card_title': 'Birding & Photography', 'category': 'birding-photography', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 9, 'duration_min': 120, 'duration_max': 150, 'cap': 4,
                'photo': 'fish-eagle-flight', 'gallery': 'fish-eagle-flight,fish-eagles,pelican,shoreline',
                'summary': 'Quiet early-morning drift for birders and photographers with extra deck space (capped at 4 riders with telephoto gear).',
                'direct_answer': 'Designed for birdwatchers and photographers seeking low-angle waterbird shots and African fish eagles. Capped at 4 guests with camera gear for clear sightlines and stability.',
                'options': [
                    ('photo_birding', 'Private Birding & Photo Boat (120 min, max 4 w/ gear)', 'PRIVATE', 'PER_BOAT', 1, 4, 4, 120, 0, 0, 120, False, Decimal('8500.00'), None),
                ],
                'fees': [],
            },
            {
                'code': 'S12', 'slug': 'group-and-corporate-lake-cruise', 'title': 'Group and Corporate Lake Cruise',
                'short_card_title': 'Group & Corporate Cruise', 'category': 'groups-day-trips', 'status': 'PUBLISHED',
                'is_featured_on_home': False, 'order': 10, 'duration_min': 60, 'duration_max': 180, 'cap': 7,
                'photo': 'jetty', 'gallery': 'jetty,shoreline,hippos',
                'summary': 'Coordinated multi-boat lake safaris for corporate teams, family celebrations, school visits, and travel agency groups.',
                'direct_answer': 'For parties of 8 or more riders, we coordinate multiple vessels departing together with dedicated captains and written group quotations.',
                'options': [
                    ('fleet_quote', 'Multi-Boat Group Charter (Quote Required)', 'GROUP', 'PER_PARTY', 8, 60, None, 90, 0, 0, 90, False, None, None),
                ],
                'fees': [],
            },
            {
                'code': 'S13', 'slug': 'hells-gate-and-lake-naivasha-day-trip', 'title': "Hell's Gate and Lake Naivasha Day Trip",
                'short_card_title': "Hell's Gate Day Trip", 'category': 'groups-day-trips', 'status': 'DRAFT',
                'is_featured_on_home': False, 'order': 11, 'duration_min': 240, 'duration_max': 360, 'cap': 7,
                'photo': 'wildebeest', 'gallery': 'wildebeest,shoreline',
                'summary': "Draft itinerary pending verified 2027 KWS Hell's Gate fees and ground transport partner confirmation.",
                'direct_answer': 'Held in DRAFT until 2027 KWS conservation fees and ground partner terms are verified.',
                'options': [],
                'fees': [],
            },
        ]

        created_exps = {}
        for spec in exp_specs:
            exp, _ = Experience.objects.update_or_create(
                code=spec['code'],
                defaults={
                    'slug': spec['slug'],
                    'title': spec['title'],
                    'short_card_title': spec['short_card_title'],
                    'category': spec['category'],
                    'status': spec['status'],
                    'is_active': True,
                    'is_featured_on_home': spec['is_featured_on_home'],
                    'order': spec['order'],
                    'duration_min_minutes': spec['duration_min'],
                    'duration_max_minutes': spec['duration_max'],
                    'duration_confirmed': (spec['status'] == 'PUBLISHED'),
                    'max_capacity': spec['cap'],
                    'capacity_confirmed': (spec['status'] == 'PUBLISHED'),
                    'direct_answer': spec['direct_answer'],
                    'summary': spec['summary'],
                    'body': (
                        f"{spec['direct_answer']}\n\n"
                        "Every Sunfish boat outing begins with a safety briefing and life-jacket fitting before leaving the jetty. "
                        "Your local captain adapts the route to wind conditions and shoreline wildlife activity without rushing or crowding animals."
                    ),
                    'hero_photo_key': spec['photo'],
                    'gallery_photo_keys': spec['gallery'],
                    'seo_title': f"{spec['title']} | Sunfish Boat Rides Naivasha"[:70],
                    'meta_description': spec['summary'][:158],
                    'reviewer': 'Sunfish Staging Review',
                    'last_reviewed_at': today,
                },
            )
            created_exps[spec['code']] = exp
            exp.captains.set([peter, james])

            # Details & itinerary
            if not exp.details.exists():
                for kind, text in [
                    ('INCLUDED', 'Licensed local boat captain (Peter, James, or assigned Sunfish crew)'),
                    ('INCLUDED', 'Fitted adult and child marine life jackets'),
                    ('INCLUDED', 'Boat charter and fuel for the confirmed route and boating duration'),
                    ('EXCLUDED', 'Crescent Island Game Sanctuary or park entry fees (payable directly unless explicitly stated)'),
                    ('EXCLUDED', 'Road transfers from Nairobi or non-lakeside hotels unless quoted separately'),
                    ('EXCLUDED', 'Optional crew or sanctuary walking-guide gratuities'),
                ]:
                    ExperienceDetail.objects.create(experience=exp, kind=kind, text=text)

            if not exp.itinerary_steps.exists():
                ItineraryStep.objects.create(experience=exp, order=1, title='Meet & safety briefing', description='Arrive 15 minutes before launch for life-jacket fitting and route overview.')
                ItineraryStep.objects.create(experience=exp, order=2, title='Lake Naivasha wildlife cruise', description='Explore calm shoreline channels, hippo resting bays, and waterbird habitats.')
                ItineraryStep.objects.create(experience=exp, order=3, title='Return to boarding jetty', description='Unhurried return to the same agreed jetty with local dining or onward planning tips.')

            if not exp.faqs.exists():
                ExperienceFAQ.objects.create(
                    experience=exp, order=1,
                    question=f'Is the {exp.title} instantly confirmed when I submit a request?',
                    answer='No. Every request is checked by our team for boat availability, weather conditions, exact boarding jetty, and final pricing before confirmation.',
                )
                ExperienceFAQ.objects.create(
                    experience=exp, order=2,
                    question='Are life jackets provided for both adults and children?',
                    answer='Yes. Fitted life jackets are provided for every rider and worn while on open water. Please share children’s ages ahead of time.',
                )

            for idx, opt_tuple in enumerate(spec['options'], start=1):
                (
                    ocode, oname, mode, unit, min_g, max_g, eq_cap,
                    boat_m, walk_m, wait_m, elapsed_m, landing, amt, child_amt,
                ) = opt_tuple
                opt, _ = ExperienceOption.objects.update_or_create(
                    experience=exp,
                    code=ocode,
                    defaults={
                        'name': oname,
                        'mode': mode,
                        'pricing_unit': unit,
                        'min_guests': min_g,
                        'max_guests': max_g,
                        'equipment_max_guests': eq_cap,
                        'boating_minutes': boat_m,
                        'walking_minutes': walk_m,
                        'waiting_minutes': wait_m,
                        'waiting_limit_minutes': wait_m if wait_m else None,
                        'expected_elapsed_minutes': elapsed_m,
                        'sanctuary_landing_included': landing,
                        'guide_status': 'SEPARATE_SANCTUARY' if landing else 'NOT_APPLICABLE',
                        'overtime_policy_status': 'PENDING',
                        'quote_only': (amt is None),
                        'status': 'APPROVED',
                        'is_active': True,
                        'order': idx,
                        'verified_at': today,
                    },
                )
                if spec['fees']:
                    opt.fee_components.set(spec['fees'])
                if amt is not None:
                    Tariff.objects.update_or_create(
                        option=opt,
                        channel='PUBLIC_RETAIL',
                        partner_org=None,
                        audience_band='ALL',
                        currency='KES',
                        effective_from=date(2026, 1, 1),
                        defaults={
                            'pricing_unit': unit,
                            'amount': amt,
                            'child_amount': child_amt,
                            'effective_until': date(2027, 12, 31),
                            'approval_status': 'APPROVED',
                            'is_active': True,
                            'source_evidence': 'Synthetic staging tariff — replace with owner-approved 2027 tariff before launch',
                            'approved_by': 'staging_seed',
                            'approved_at': timezone.now(),
                        },
                    )

        # Sunset departure window rule
        if 'S06' in created_exps:
            DepartureWindowRule.objects.update_or_create(
                experience=created_exps['S06'],
                route_name='Sunset Safe Daylight Return Window',
                defaults={
                    'earliest_start': time(15, 30),
                    'latest_start': time(17, 15),
                    'latest_return': time(18, 30),
                    'status': 'APPROVED',
                },
            )

        # 5. Deduplicated Hotel Pickup Candidates (ALL start UNKNOWN until verified by operations!)
        hotels = [
            ('Lake Naivasha Sopa Resort', 'Sopa Lodge, Sopa Naivasha', 'Moi South Lake Road'),
            ('Enashipai Resort & Spa', 'Enashipai', 'Moi South Lake Road'),
            ('Lake Naivasha Resort', 'LNR', 'Moi South Lake Road'),
            ('Sawela Lodges', 'Sawela', 'Moi South Lake Road'),
            ('Lake Naivasha Simba Lodge', 'Simba Lodge', 'Moi South Lake Road'),
            ('Lake Naivasha Country Club', 'Muthu Lake Naivasha Country Club', 'Moi South Lake Road'),
            ('Lake Naivasha Crescent Camp', 'Crescent Camp', 'Moi South Lake Road'),
            ('Naivasha Kongoni Lodge', 'Kongoni Lodge', 'Moi South Lake Road'),
            ('Elsamere Conservation Centre', 'Elsamere', 'Moi South Lake Road'),
            ('Chui Lodge', 'Oserengoni Chui Lodge', 'Moi South Lake Road'),
            ('Kiboko Luxury Camp', 'Kiboko Camp', 'Moi South Lake Road'),
            ('Great Rift Valley Lodge', 'GRVL', 'North Lake / Eburru Ridge'),
            ('Karagita Public Beach Area', 'Karagita Beach', 'Moi South Lake Road'),
        ]
        for idx, (hname, aliases, area) in enumerate(hotels, start=1):
            PickupOffering.objects.update_or_create(
                slug=hname.lower().replace('&', 'and').replace("'", '').replace(' ', '-'),
                defaults={
                    'name': hname,
                    'aliases': aliases,
                    'location_area': area,
                    'status': 'UNKNOWN',
                    'marketing_permission': False,
                    'public_page_enabled': False,
                    'order': idx,
                    'is_active': True,
                },
            )

        # 6. 10 Original Fact-Checked Sunfish Launch Guides (PRD §13)
        guides = [
            (
                'lake-naivasha-boat-ride-prices-guide',
                'How Lake Naivasha Boat Ride Pricing Works: Per Boat vs Per Person',
                'PRICE_PLANNING', True, 'shoreline', 'S01',
                'Lake Naivasha boat rides are priced either per whole private boat (typically covering up to 7 riders) or per person on shared departures. Third-party entry charges such as Crescent Island Game Sanctuary are always separate.',
                'Choosing between a private whole-boat fare and per-person seats depends mainly on your party size and how flexible you want your pace to be. For three or more travellers, a private charter often works out lower per guest while giving your party dedicated time for hippo spotting and photography.\n\nAlways check three things before confirming any Lake Naivasha boat quote: whether the price is per boat or per person, exact boating and waiting minutes included, and which third-party sanctuary or park admission fees are paid directly at the gate.',
            ),
            (
                'crescent-island-boat-transfer-and-walking-safari',
                'Planning a Crescent Island Boat Transfer and Walking Safari',
                'CRESCENT_ISLAND', True, 'giraffes', 'S04',
                'Crescent Island Game Sanctuary is reached by a short boat ride across Lake Naivasha, followed by an unhurried guided walk among giraffes, zebras, waterbuck and wildebeest. Confirm boat waiting limits and separate sanctuary admission before departure.',
                'Visitors generally choose between two boat arrangements for Crescent Island: a direct return boat transfer with an agreed waiting window, or a combined scenic wildlife cruise that adds hippo and birdlife viewing along the shoreline before landing.\n\nRemember that Crescent Island operates its own sanctuary entry schedule and admission fees in KES (citizens/residents) and USD (non-residents). Leave comfortable margin before late-afternoon gate and return-boarding cutoffs.',
            ),
            (
                'best-time-for-a-lake-naivasha-boat-ride',
                'Best Time of Day for a Lake Naivasha Boat Ride',
                'TIME_OF_DAY', True, 'sunset', 'S05',
                'Early morning (06:30 to 10:30 EAT) brings the calmest water and peak birdlife activity on Lake Naivasha. Midday works well for Crescent Island walks, while late afternoon offers warm golden-hour sunset cruises before dusk.',
                'Lake Naivasha sits at high altitude in the Great Rift Valley, which gives it cool crisp mornings and occasional breezy afternoons. Starting early reduces choppy water, makes wildlife photography easier, and lets you pair a boat safari with a Crescent Island walk before afternoon clouds build.\n\nIf you prefer golden-hour sunset views, allow flexible departure timing so your captain can monitor wind conditions and ensure a safe return before dark.',
            ),
            (
                'lake-naivasha-wildlife-hippos-and-birdwatching',
                'Wildlife and Birdwatching on Lake Naivasha: What You May See',
                'WILDLIFE', True, 'hippos', 'S02',
                'Lake Naivasha supports resident hippo pods and hundreds of waterbird species including African fish eagles, pelicans, cormorants, malachite kingfishers and jacanas. Because wildlife is wild, responsible captains keep safe distances and never guarantee sightings.',
                'Rather than chasing animals for close-up photos, experienced Lake Naivasha captains cut engine speed early and drift quietly along papyrus edges. This keeps hippo pods relaxed and creates far better observation opportunities for families and photographers.\n\nMorning hours are especially rewarding for watching African fish eagles swoop across open bays and spotting pelicans and herons feeding in shallow margins.',
            ),
            (
                'getting-to-lake-naivasha-from-nairobi-boat-launch',
                'Getting to Lake Naivasha From Nairobi for a Day Boat Trip',
                'LOGISTICS', False, 'jetty', 'S01',
                'Lake Naivasha lies roughly 90 to 100 km northwest of Nairobi along the escarpment highway—usually 2 to 2.5 hours by road depending on city traffic. Plan an early departure from Nairobi to catch calm morning water.',
                'Day-trippers leaving Nairobi by 06:30–07:00 EAT typically reach Moi South Lake Road in time for a calm mid-morning boat safari and an optional Crescent Island walk before lunch.\n\nBecause jetty access varies by hotel and seasonal water levels, confirm your exact boarding point or lakeside hotel pickup arrangement with our team before you set off.',
            ),
            (
                'private-vs-shared-boat-rides-lake-naivasha',
                'Private Boat Charter vs Shared Boat Ride on Lake Naivasha',
                'OCCASIONS', False, 'shoreline', 'S07',
                'Private charters give couples, families and photographers exclusive use of the boat and flexible pacing. Shared seats can suit solo travellers or pairs when a confirmed shared departure meets minimum passenger numbers.',
                'With a private whole-boat booking, you control departure timing, photography pauses, and whether to add a Crescent Island crossing—without waiting for other parties to assemble.\n\nShared seats are subject to minimum occupancy on your chosen date, so solo travellers should confirm availability early on WhatsApp.',
            ),
            (
                'family-boat-rides-lake-naivasha-safety-guide',
                'Family Boat Rides on Lake Naivasha: Safety, Children & Packing Tips',
                'OCCASIONS', False, 'hippo-calf', 'S08',
                'Lake Naivasha boat rides are family-friendly when operated in calm morning hours with properly fitted adult and child life jackets. Share children’s ages when enquiring so suitable safety gear is prepared before boarding.',
                'A 60 to 75-minute morning cruise is usually the sweet spot for younger children—long enough to see hippos and waterbirds without midday heat or choppy wind.\n\nPack sun hats, lightweight layers for the cool morning breeze, drinking water, and binoculars. Every child and infant counts toward the boat’s safe passenger capacity.',
            ),
            (
                'lake-naivasha-photography-and-sunrise-light',
                'Lake Naivasha Photography Guide: Light, Lenses & Boat Seating',
                'WILDLIFE', False, 'fish-eagle-flight', 'S10',
                'For sharp bird and wildlife photography on Lake Naivasha, book an early-morning private boat capped at 4 riders with gear so everyone has unobstructed sightlines and room for long lenses.',
                'Morning golden light between 06:30 and 09:00 EAT delivers soft contrast on waterbirds and clean reflections across the lake. Keeping boat occupancy low (up to 4 photographers) minimizes hull rocking while tracking African fish eagles in flight.\n\nBring a dry bag for spray protection, fast shutter settings for flying birds, and spare batteries for cool highland mornings.',
            ),
            (
                'lake-naivasha-weather-safety-and-cancellation-guide',
                'Lake Naivasha Weather, Wind Patterns & Safe Rescheduling',
                'LOCAL_EXPERTISE', False, 'pelican', 'S06',
                'Afternoon rain squalls and wind chop can build quickly over Lake Naivasha. Safety always comes first: if water conditions are unsafe, departures are delayed or rescheduled without penalty.',
                'Highland weather around Naivasha can shift from sunny morning skies to sudden afternoon gusts, especially during rainy seasons. Captains assess wind speed and wave chop at the jetty before every departure.\n\nLife jackets are mandatory on open water, and flexible departure windows help ensure your trip remains smooth and enjoyable.',
            ),
            (
                'planning-a-group-or-agency-boat-charter-naivasha',
                'Planning a Group Charter or Travel Agency Boat Itinerary on Lake Naivasha',
                'OCCASIONS', False, 'zebras', 'S12',
                'Travel agencies, DMCs and group organizers should confirm private whole-boat counts, exact boating vs walking/waiting minutes, separate sanctuary admission payees, and overtime policies in writing before quoting clients.',
                'When organizing multi-boat groups or inbound agency itineraries on Lake Naivasha, clarity prevents day-of surprises. Confirm whether quotes are net whole-boat fares, separate KES vs USD third-party attraction charges, and explicitly state whether an enquiry is quote-only (no hold) or a confirmed booking instruction.\n\nVisit our Travel Agency Partnerships page for direct supplier coordination and quote-only WhatsApp handoffs.',
            ),
        ]
        for slug, title, cluster, feat, photo, exp_code, direct, body in guides:
            art, _ = EditorialArticle.objects.update_or_create(
                slug=slug,
                defaults={
                    'title': title,
                    'cluster': cluster,
                    'status': 'PUBLISHED',
                    'is_active': True,
                    'is_featured': feat,
                    'direct_answer': direct,
                    'excerpt': direct[:260],
                    'body': body,
                    'hero_photo_key': photo,
                    'related_experience': created_exps.get(exp_code),
                    'seo_title': f'{title[:52]} | Sunfish',
                    'meta_description': direct[:155],
                    'published_at': today,
                    'last_reviewed_at': today,
                },
            )
            if not art.sources.exists():
                ArticleSource.objects.create(
                    article=art,
                    source_name='Sunfish Boat Rides Naivasha Operational Review',
                    claim_supported='Lake safety, departure timing, and transparent fee separation guidance',
                    verified_at=today,
                )

        # 7. Original Sunfish FAQs (Consumer + B2B Agency)
        faq_items = [
            ('PRICES', 'Are boat rides priced per boat or per person?', 'Both options exist depending on the experience. Private charters are priced per whole boat (covering up to the approved passenger limit), while shared departures are priced per person subject to minimum riders.'),
            ('PRICES', 'Are Crescent Island or park entry fees included in the boat fare?', 'No. Lake Naivasha has no general lake entry fee, while third-party attractions such as Crescent Island Game Sanctuary charge separate admission fees paid directly to the sanctuary in KES or USD depending on visitor category.'),
            ('BOOKING', 'Does submitting a website enquiry automatically reserve a boat?', 'No. Submitting a request creates a durable reference (SF-XXXXX) so our team can verify weather, captain availability, meeting point, and final pricing. No boat is reserved until you explicitly confirm.'),
            ('BOOKING', 'Can I message Sunfish on WhatsApp without filling out a form?', 'Yes. Direct WhatsApp links work immediately with a single tap—no login, mandatory form, or contact capture is required before chatting with our team.'),
            ('CRESCENT_ISLAND', 'What is the difference between a Crescent Island transfer and a combined wildlife safari?', 'A return transfer focuses on crossing directly to Crescent Island and waiting while you walk, whereas a combined safari adds scenic hippo and birdlife cruising along the shoreline before landing and returning to the same jetty.'),
            ('SAFETY_WEATHER', 'What happens if Lake Naivasha gets windy or rainy before departure?', 'Safety comes first. If lake conditions exceed safe boating thresholds, our captain and reservations team will reschedule or adjust your departure window at no weather penalty.'),
            ('LOGISTICS', 'Can Sunfish pick us up directly from our lakeside hotel jetty?', 'Hotel jetty boarding depends on current water levels and each property’s access permission. Check our Hotel Pickup directory or share your hotel name on WhatsApp so we can confirm the most convenient boarding option.'),
            ('AGENCY_B2B', 'Can travel agencies request a quotation without holding or reserving a boat?', 'Yes. Every agency quote request defaults to QUOTE_ONLY with an explicit no-hold safeguard. No boat capacity is debited, and no reservation or deposit request is created until your agency sends explicit confirmation.'),
            ('AGENCY_B2B', 'How are Crescent Island sanctuary admission, walking guides, and overtime handled for agency groups?', 'Operator whole-boat net fares and third-party sanctuary admission fees are itemized separately by currency and payee. Waiting limits, walking guide arrangements, taxes, jetty fees, and overtime rates are stated transparently—any unconfirmed term is marked pending rather than assumed free.'),
            ('AGENCY_B2B', 'Do you return agency guests to the same boarding jetty?', 'Yes, standard private Crescent Island and wildlife itineraries return to the same agreed boarding jetty unless a different drop-off jetty is explicitly arranged and confirmed in advance.'),
        ]
        for idx, (cat, q, a) in enumerate(faq_items, start=1):
            FAQ.objects.update_or_create(
                question=q,
                defaults={'category': cat, 'answer': a, 'order': idx, 'is_active': True, 'last_reviewed_at': today},
            )

        # 8. Canonical GBP Services mapping
        for num, name, slug, cluster, code in [
            (1, 'Guided Lake Naivasha Boat Rides', 'guided-lake-naivasha-boat-rides', 'Wildlife', 'S01'),
            (2, 'Private Boat Safari Charters', 'private-boat-safari-charters', 'Private', 'S07'),
            (3, 'Crescent Island Boat Transfers & Walks', 'crescent-island-boat-transfers', 'Crescent Island', 'S04'),
            (4, 'Sunset Boat Cruises on Lake Naivasha', 'sunset-boat-cruises', 'Sunset', 'S06'),
            (5, 'Birdwatching & Photography Boat Safaris', 'birdwatching-photography-boat-safaris', 'Birding', 'S10'),
            (6, 'Group & Travel Agency Boat Charters', 'group-agency-boat-charters', 'Groups & B2B', 'S12'),
        ]:
            GBPService.objects.update_or_create(
                number=num,
                defaults={
                    'name': name,
                    'slug': slug,
                    'primary_cluster': cluster,
                    'description': f'Operated by Sunfish Boat Rides Naivasha — {name}.',
                    'experience': created_exps.get(code),
                    'last_verified_at': today,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f'Seeded synthetic Sunfish staging dataset: {Experience.objects.count()} experiences, '
            f'{PickupOffering.objects.count()} pickup locations, {EditorialArticle.objects.count()} original guides, '
            f'{Captain.objects.count()} captains (Peter & James), {FAQ.objects.count()} FAQs.'
        ))
