"""Cluster 09 — 12 Months on Lake Naivasha + Weather, Wind & Health/Safety (20 guides — Captain James)."""
from apps.editorial.renderer import render_sunfish_article

_MONTH_SPECS = [
    ('january', 'January', 'Dry & Sunny Peak', 'Bright crisp mornings, clear Mount Longonot views, calm early water, and northern migratory waterbirds still active across papyrus bays.', 'Ideal month for combining 07:30 boat safaris with dry Crescent Island walking trails.'),
    ('february', 'February', 'Warm Dry Highland Season', 'Warm sunny mornings, excellent visibility across the Rift Valley, peak Palearctic waders and ospreys, and light afternoon breezes.', 'One of the absolute best months of the year for sunrise photography and family boat outings.'),
    ('march', 'March', 'Late Dry Into First Showers', 'Calm warm mornings transitioning toward late-month pre-rain cloud drama; dry grassy trails on Crescent Island early in the month.', 'Book morning slots (07:00–10:30 EAT) as late-March afternoons occasionally bring short convective showers.'),
    ('april', 'April', 'Long Rains Green Season', 'Lush emerald shores, vivid breeding plumage on weavers and jacanas, dramatic Rift Valley cloudscapes, and quieter weekday jetties.', 'Mornings frequently start surprisingly clear and calm—schedule boat rides early before afternoon rain builds.'),
    ('may', 'May', 'Green & Quiet Season', 'Vibrant papyrus margins, swollen Aberdare inflows, active morning birdlife, and peaceful uncrowded Crescent Island trails between showers.', 'Stay flexible on departure hour; Sunfish shifts slots around passing rain squalls with zero weather penalty.'),
    ('june', 'June', 'Cool Clearing Highland Air', 'Rains taper off into crisp cool mornings (pack a fleece!), green lush grazing on Crescent Island, and steady calm dawn water.', 'Great value transition month before July–August peak holiday traffic arrives.'),
    ('july', 'July', 'Cool Dry Safari Peak', 'Cool overcast-to-bright highland mornings, minimal rain risk, dry Crescent Island footpaths, and busy Kenyan & international safari season.', 'Pack a warm morning windbreaker—Lake Naivasha at 1,884m feels crisp at 07:00 AM in July.'),
    ('august', 'August', 'Peak School Holiday & Migration Season', 'Dry skies, pleasant daytime warmth, bustling school-holiday weekends, and high demand for Masai Mara–Naivasha transit stops.', 'Reserve weekend and holiday morning private boats 24–48 hours ahead on WhatsApp (+254 742 410 325).'),
    ('september', 'September', 'Clear Dry Late Winter', 'Quieter than August once schools reopen, with reliably dry mornings, calm sunrise reflections, and crisp wildlife visibility.', 'A hidden-gem month combining dry-season weather with relaxed midweek lake bays.'),
    ('october', 'October', 'Warm Shoulder & Arriving Migrants', 'Warm bright mornings as northern migratory waterbirds begin returning to Lake Naivasha ahead of short rains.', 'Superb month for birders, Mashujaa Day family outings, and sunset boat cruises.'),
    ('november', 'November', 'Short Rains & Dramatic Skies', 'Brief refreshing afternoon showers, lush green acacia foliage, vibrant bird activity, and crystal-clear post-rain mornings.', 'Book 07:00–10:30 EAT launches to catch the calmest, brightest window of each day.'),
    ('december', 'December', 'Festive Holiday & Migrant Peak', 'Clearing skies by mid-December, full northern migrant birdlists, lush landscapes, and festive family gatherings along Moi South Lake Road.', 'Christmas and New Year slots fill quickly—message Captain James or Captain Peter early to lock preferred morning hours.'),
]

_SAFETY_SPECS = [
    ('reading-afternoon-wind-shifts-on-lake-naivasha', 'Reading Afternoon Wind Shifts on Lake Naivasha: Why Morning Water Is Calmer', 'TIME_OF_DAY', 'shoreline', 'S05', 'Thermal heating across the Great Rift Valley floor regularly generates afternoon gusts over Lake Naivasha between 13:30 and 16:30 EAT—creating short steep chop that experienced captains anticipate by launching early or hugging sheltered leeward shores.', 'If gusts exceed comfortable limits, Sunfish delays or reschedules your ride rather than bouncing passengers across choppy open water.'),
    ('thunderstorm-and-lightning-safety-policy-lake-naivasha', 'Thunderstorm & Lightning Safety Policy on Lake Naivasha Boat Rides', 'LOCAL_EXPERTISE', 'sunset', 'S06', 'Lightning over open freshwater is never worth gambling with—Sunfish monitors storm buildup over the Aberdares and Eburru hills before every departure and keeps boats safely ashore until thunder passes cleanly.', 'Weather delays or reschedules initiated for safety carry zero penalty—guest safety always comes before timetables.'),
    ('adult-and-child-life-jacket-standards-lake-naivasha', 'Adult & Child Life-Jacket Standards on Sunfish Boat Rides Naivasha', 'LOCAL_EXPERTISE', 'hippo-calf', 'S08', 'Every Sunfish vessel carries properly sized adult and child marine flotation vests—checked, buckled, and adjusted before leaving the jetty so every rider stays buoyant and comfortable across open water.', 'Always share children’s ages ahead on WhatsApp so Captain James or Captain Peter loads correctly scaled child vests before you arrive.'),
    ('highland-sun-and-uv-protection-at-1884m-naivasha', 'Highland UV & Sunburn Protection on Lake Naivasha (1,884m Altitude)', 'LOCAL_EXPERTISE', 'pelican', 'S01', 'Because Lake Naivasha sits at 1,884 metres elevation near the equator and water reflects sunlight upward, visitors can sunburn quickly even under cool morning breezes—pack SPF 30+ sunscreen, polarized sunglasses, and a secure sun hat.', 'Reapply sunscreen before stepping ashore for a 90-minute open-grassland walk on Crescent Island.'),
    ('what-to-wear-for-chilly-naivasha-morning-boats', 'Dressing for Chilly Lake Naivasha Morning Boat Rides (Layering Guide)', 'TIME_OF_DAY', 'shoreline', 'S05', 'Pre-dawn air over Lake Naivasha often sits between 10°C and 14°C—and boat breeze makes it feel cooler still. Wear a breathable base layer under a light fleece or windbreaker that peels off easily once midday sunshine warms the valley.', 'Skip loose wide-brim hats without chin straps; lake gusts love claiming unsecured hats.'),
    ('motion-comfort-and-preventing-chop-discomfort', 'Do People Get Seasick on Lake Naivasha? Comfort Tips for Sensitive Guests', 'LOCAL_EXPERTISE', 'hippos', 'S08', 'Unlike ocean swells, Lake Naivasha is an enclosed freshwater lake that stays remarkably flat during morning hours (06:30–10:30 EAT)—making motion sickness very rare when you book early calm water and sit centrally in the boat.', 'Looking toward the distant horizon hills rather than down at a phone screen keeps sensitive riders feeling completely steady.'),
    ('safe-boarding-and-shoreline-footing-lake-naivasha', 'Safe Boat Boarding & Shoreline Footing Tips on Lake Naivasha', 'LOCAL_EXPERTISE', 'jetty', 'S01', 'Always wait for your captain to steady the bow and extend a helping hand before stepping onto the boat deck—step onto the stable centre floor rather than the gunwale edge, and keep one hand free rather than clutching loose phones.', 'Flat closed shoes or grippy sandals make stepping onto damp jetties or Crescent Island banks effortless.'),
    ('bilharzia-and-freshwater-contact-safety-naivasha', 'Freshwater Contact & Bilharzia Prevention on Lake Naivasha: Simple Rules', 'LOCAL_EXPERTISE', 'fish-eagles', 'S01', 'You cannot catch bilharzia simply by riding in a boat on Lake Naivasha—parasites transmit only through direct skin contact with infested shallow shoreline water. Keep hands and feet inside the boat, avoid wading barefoot, and enjoy the lake completely dry and safe.', 'A quick rinse or hand sanitizer after handling damp mooring ropes or walking ashore is good everyday travel hygiene.'),
]

ARTICLES = []

for m_slug, m_name, m_tag, m_desc, m_tip in _MONTH_SPECS:
    direct = f'Lake Naivasha boat rides operate daily throughout {m_name} ({m_tag}): {m_desc}'
    body = render_sunfish_article({
        'intro': [
            direct,
            f'Here is Captain James’s month-specific planning breakdown for visiting Lake Naivasha with Sunfish Boat Rides Naivasha in {m_name} 2027.',
        ],
        'table': {
            'caption': f'Lake Naivasha in {m_name} 2027: Quick Weather & Boat Snapshot',
            'headers': ['Planning Factor', f'{m_name} Outlook'],
            'rows': [
                ['Season Profile', m_tag],
                ['Best Daily Boat Window', '06:30 – 10:30 EAT (calmest water & clearest birdlife)'],
                ['What To Pack', 'Light morning fleece, sun hat, SPF 30+, closed walking shoes'],
                ['Direct Confirmation', 'WhatsApp Sunfish on +254 742 410 325'],
            ],
        },
        'sections': [
            {
                'heading': f'What to expect on Lake Naivasha in {m_name}',
                'paragraphs': [m_desc, m_tip],
                'bullets': [
                    'Early morning launches beat both afternoon wind shifts and midday UV glare.',
                    'Hippos, pelicans, and African fish eagles reside on Lake Naivasha year-round.',
                    'All weather-related delays or reschedules with Sunfish carry zero penalty.',
                ],
                'links': [('/experiences/', 'Compare Boat Experiences'), ('/prices/', '2027 Prices & Fees')],
            },
            {
                'heading': f'Booking your {m_name} boat ride smoothly',
                'paragraphs': [
                    f'Share your preferred {m_name} date, guest count, and whether you want to include Crescent Island via WhatsApp (+254 742 410 325) for immediate captain confirmation.',
                ],
                'links': [('/crescent-island/', 'Crescent Island Guide'), ('/plan-your-ride/', 'Optional Trip Planner')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain James',
            'text': f'{m_tip} Check in with us on +254 742 410 325 the afternoon before your {m_name} trip for a live local lake-wind update.',
        },
        'faqs': [
            (f'Is {m_name} a good month for a Lake Naivasha boat ride?', f'Yes—Lake Naivasha is a year-round destination and {m_name} rewards morning visitors with resident hippos and rich birdlife.'),
            ('What happens if rain starts before our boat launches?', 'Safety comes first—we wait out brief highland showers or reschedule your departure window with zero penalty.'),
        ],
    })
    ARTICLES.append({
        'slug': f'lake-naivasha-boat-ride-in-{m_slug}-weather-guide',
        'title': f'Lake Naivasha Boat Ride in {m_name} (2027): Weather, Wildlife & Best Times',
        'cluster': 'TIME_OF_DAY',
        'captain_slug': 'captain-james',
        'photo': 'sunset' if m_slug in ('february', 'august', 'december') else 'shoreline',
        'exp_code': 'S05',
        'direct_answer': direct,
        'body': body,
    })

for slug, title, cluster, photo, exp_code, direct, p1 in _SAFETY_SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            'At Sunfish Boat Rides Naivasha, transparent safety briefings and calm highland seamanship come before everything else. Captain James outlines what every guest should know below.',
        ],
        'table': {
            'caption': f'Safety & Comfort Reference: {title}',
            'headers': ['Safety Check', 'Sunfish Operating Standard'],
            'rows': [
                ['Pre-Launch Briefing', 'Mandatory life-jacket fit check & shoreline stability assist'],
                ['Weather Rule', 'Captains verify wind chop & storm radar before every launch'],
                ['Operating Hours', 'Strictly daylight (06:30–18:00 EAT)'],
                ['Direct Desk', 'WhatsApp +254 742 410 325 for live lake conditions'],
            ],
        },
        'sections': [
            {
                'heading': 'Practical preparation before stepping aboard',
                'paragraphs': [
                    p1,
                    'Knowing how highland altitude, afternoon winds, and freshwater etiquette work helps families, non-swimmers, and international travellers relax completely on the water.',
                ],
                'bullets': [
                    'Share any children’s ages or mobility support needs when booking.',
                    'Dress in breathable layers for 1,884m mornings plus bright midday sun.',
                    'Trust your captain’s call whenever sudden Rift Valley weather rolls in.',
                ],
                'links': [('/booking-policy/', 'Booking & Weather Policy'), ('/captains/', 'Meet Captains Peter & James')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain James',
            'text': f'{p1} Never hesitate to ask us for a live morning wind check on +254 742 410 325 before you drive down.',
        },
        'faqs': [
            ('Do Sunfish captains cancel or reschedule for bad weather?', 'Yes—if wind chop or lightning makes boating unsafe, we delay or reschedule cleanly with zero weather penalty.'),
            ('Are life jackets mandatory for all passengers?', 'Yes—fitted adult and child life jackets are provided and worn on open water on every single Sunfish outing.'),
        ],
    })
    ARTICLES.append({
        'slug': slug,
        'title': title,
        'cluster': cluster,
        'captain_slug': 'captain-james',
        'photo': photo,
        'exp_code': exp_code,
        'direct_answer': direct,
        'body': body,
    })
