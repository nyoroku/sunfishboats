"""Cluster 04 — Crescent Island, Hell's Gate & Naivasha Combos (20 guides — Captain Peter)."""
from apps.editorial.renderer import render_sunfish_article

_SPECS = [
    ('crescent-island-walking-safari-with-children-guide', 'Crescent Island Walking Safari With Kids: Pace, Safety & Snacks', 'CRESCENT_ISLAND', 'giraffes', 'S04', 'Crescent Island is one of Kenya’s best family wildlife walks because there are no lions or leopards, gentle grassy paths suit kids aged 4+, and wild giraffes and zebras appear within minutes of stepping off your Sunfish boat.', 'Bring sun hats, plenty of water, closed shoes, and keep children calmly beside adults—especially near water margins where hippos rest.', 'Most families love spending 60 to 90 minutes ashore before returning across the lake for lunch.'),
    ('crescent-island-for-seniors-and-relaxed-walkers', 'Crescent Island for Seniors & Leisurely Walkers: Flat Trails & Boat Support', 'CRESCENT_ISLAND', 'zebras', 'S03', 'You do not need to climb steep hills to enjoy Crescent Island—the central meadow loop stays gently undulating, and your Sunfish captain can tailor boat waiting times so seniors walk completely at their own unhurried rhythm.', 'Tell Captain Peter ahead if anyone needs steady hand support when stepping onto or off the boat at the shoreline.', 'An unhurried 60-minute scenic boat cruise plus a gentle 45–60 minute lakeside walk delivers rich wildlife with minimal fatigue.'),
    ('morning-vs-afternoon-crescent-island-walking-safari', 'Morning vs Afternoon on Crescent Island: Shade, Heat & Cutoff Times', 'CRESCENT_ISLAND', 'giraffes', 'S04', 'Morning visits (08:30–11:30 EAT) bring cooler highland breezes, active grazing zebras and giraffes, and plenty of buffer before Crescent Island’s 16:30 last entry and 17:45 return-boarding cutoffs.', 'Afternoon visits still reward visitors with warm golden light, provided you board your outbound boat no later than 14:45–15:00 EAT.', 'Check sky conditions over the Aberdare hills before late-afternoon landings in rainy seasons.'),
    ('crescent-island-walking-guide-what-to-expect', 'Should You Walk With a Crescent Island Sanctuary Guide? What to Expect', 'CRESCENT_ISLAND', 'waterbuck', 'S04', 'Walking with a local Crescent Island sanctuary guide adds huge value—they track where Rothschild giraffe herds are browsing that morning, keep safe buffers from shoreline hippos, and explain Rift Valley plant and bird ecology.', 'Sanctuary walking guides are separate from your Sunfish boat captain, who stays with the boat at the landing point during your walk.', 'Confirm guide arrangements directly at the sanctuary gate and carry small KES notes if you wish to tip.'),
    ('crescent-island-solo-walker-logistics-guide', 'Visiting Crescent Island Solo: Boat Transfer & Walking Safety Tips', 'CRESCENT_ISLAND', 'zebra-pair', 'S03', 'Solo travellers regularly visit Crescent Island safely by booking a Sunfish return transfer and walking the clearly marked grassy peninsula—usually accompanied by a friendly sanctuary ranger for navigation and wildlife context.', 'Always agree on a clear pickup time with Captain Peter before stepping off the boat and keep his WhatsApp number handy.', 'Morning departures between 09:00 and 11:00 EAT offer the best blend of quiet trails and other friendly visitors around the main gate.'),
    ('crescent-island-by-boat-vs-by-road-comparison', 'Reaching Crescent Island by Boat vs by Road: Which Is Better in 2027?', 'CRESCENT_ISLAND', 'shoreline', 'S04', 'Although a rough track reaches Crescent Island via private sanctuary gates by road, crossing Lake Naivasha by boat is vastly more scenic—turning the transfer itself into a hippo and fish-eagle safari with zero dusty track detours.', 'Boat access drops you right onto the peninsula’s tranquil shoreline while your car waits safely at your Moi South Lake Road launch point.', 'For travellers already planning a Lake Naivasha boat ride, combining the crossing saves both time and road wear.'),
    ('crescent-island-gate-hours-and-last-entry-deadlines', 'Crescent Island Opening Hours, Last Entry & Safe Return Boarding Cutoffs', 'CRESCENT_ISLAND', 'jetty', 'S03', 'Crescent Island Game Sanctuary typically opens around 08:30 EAT, stops admitting new walkers around 16:30 EAT, and requires boat passengers to board return vessels by ~17:45 EAT so every boat clears the water before dark.', 'Because afternoon wind chop can slow crossings slightly, Sunfish plans outbound departures with generous safety margin.', 'Always reconfirm seasonal sanctuary hours on the day of travel—especially on Kenyan public holidays.'),
    ('boat-ride-plus-olkaria-geothermal-spa-naivasha-combo', 'Lake Naivasha Boat Safari + Olkaria Geothermal Spa: Ultimate Relaxing Day', 'LOGISTICS', 'sunset', 'S01', 'Pair a crisp 08:30 AM Sunfish wildlife boat safari with an afternoon soak in the naturally heated turquoise lagoons of Olkaria Geothermal Spa inside Hell’s Gate—a restorative full-day itinerary just two hours from Nairobi.', 'Remember that Olkaria Geothermal Spa sits inside Hell’s Gate National Park, so both KWS park conservation entry and separate spa admission apply.', 'Pack swimwear, flip-flops, and a towel in your car boot while keeping your morning boat ride light and warm.'),
    ('boat-ride-plus-mount-longonot-hike-weekend-plan', 'Mount Longonot Crater Hike + Lake Naivasha Boat Ride: 1-Day & 2-Day Plans', 'LOGISTICS', 'wildebeest', 'S06', 'Hike Mount Longonot’s dramatic volcanic crater rim early (07:00–11:30 EAT) while temperatures stay cool, eat along Moi South Lake Road, and reward tired legs with a peaceful 16:15 Sunfish sunset boat cruise past hippos.', 'If you have two days, do Mount Longonot Saturday morning and save Lake Naivasha + Crescent Island for a glassy Sunday morning.', 'Keep clean dry clothes in your car so you step onto your afternoon boat comfortable and dust-free.'),
    ('boat-ride-plus-hells-gate-cycling-itinerary', 'Morning Boat Safari + Afternoon Hell’s Gate Cycling: Step-by-Step Timing', 'LOGISTICS', 'zebras', 'S01', 'Doing your Lake Naivasha boat ride at 08:30–09:30 EAT before heading 20 minutes to Hell’s Gate Elsa Gate gives you smooth morning water on the lake and dry afternoon riding past Fischer’s Tower.', 'Inspect bicycle brakes and tyres at Elsa Gate before paying hire fees, and carry at least 1.5 litres of water per rider.', 'Verify KWS eCitizen payment requirements before arrival to breeze through the park gate.'),
    ('boat-ride-plus-elsamere-high-tea-and-colobus-monkeys', 'Lake Naivasha Boat Safari + Elsamere Conservation Centre Afternoon Tea', 'OCCASIONS', 'fish-eagles', 'S02', 'Few Rift Valley afternoons feel as timeless as watching African fish eagles from a Sunfish boat, then sitting under yellow-barked fever trees at Joy Adamson’s former home (Elsamere) watching black-and-white colobus monkeys over tea.', 'Confirm Elsamere’s afternoon tea seating times in advance, especially on weekends.', 'Combine a 10:30 AM boat safari or 13:00 wildlife loop with Elsamere’s 15:00 tea service along Moi South Lake Road.'),
    ('boat-ride-plus-lake-oloidien-and-crater-lake-loop', 'Exploring Lake Oloidien & Crater Lake After Your Lake Naivasha Boat Ride', 'LOGISTICS', 'pelican', 'S07', 'Drive 20 minutes southwest past Kongoni after your Sunfish cruise to visit emerald volcanic Crater Lake and neighbouring Lake Oloidien, whose slightly alkaline waters sometimes attract lesser flamingos.', 'Crater Lake Game Sanctuary charges its own separate gate fee and offers shaded rim walks with colobus monkeys.', 'A two-day Naivasha stay gives you ample breathing room to enjoy both basins without rushing.'),
    ('eburru-forest-hike-and-lake-naivasha-boat-weekend', 'Eburru Forest Mountain Bongo Trail + Lake Naivasha Boat Safari Weekend', 'LOGISTICS', 'shoreline', 'S05', 'Pair cool montane mist walks in Eburru Forest (home to rare mountain bongo conservation work and natural steam vents) with a calm early-morning hippo and birdwatching boat safari down on Lake Naivasha.', 'Eburru Forest roads can turn muddy after heavy rains—a higher-clearance vehicle is advisable for forest trails, whereas Moi South Lake Road jetties remain sedan-friendly.', 'Base yourself along the lake for easy sunrise boat access and drive up to Eburru after breakfast.'),
    ('kariandusi-prehistoric-site-and-naivasha-day-combo', 'Kariandusi Prehistoric Site, Elementaita & Lake Naivasha Cultural Day', 'LOGISTICS', 'hippos', 'S01', 'History and nature lovers travelling the Rift Valley can combine a morning Lake Naivasha boat safari with an afternoon visit to Kariandusi Prehistoric Museum (40 minutes northwest) overlooking Lake Elementaita.', 'Start on Lake Naivasha at 08:30 EAT so you enjoy peak morning wildlife before driving northwest along the A104.', 'Excellent educational pairing for families with older children and visiting international guests.'),
    ('one-day-lake-naivasha-itinerary-from-nairobi', 'The Perfect 1-Day Lake Naivasha Itinerary From Nairobi (2027 Timetable)', 'LOGISTICS', 'giraffes', 'S04', 'Leave Nairobi at 06:45 EAT, stop 15 minutes at the Great Rift Valley Viewpoint, launch a 09:30 Sunfish Boat Safari + Crescent Island Walk, enjoy lakeside lunch at 12:45, and cruise back up the escarpment by 14:30 before Sunday queues.', 'Keeping the day focused on two high-quality experiences beats cramming four rushed stops.', 'Message Captain Peter on WhatsApp (+254 742 410 325) the evening prior to lock your exact jetty pin.'),
    ('two-day-weekend-lake-naivasha-itinerary-guide', '2-Day Lake Naivasha Weekend Itinerary: Boats, Island, Parks & Dining', 'OCCASIONS', 'sunset', 'S07', 'On Saturday, settle into your Moi South Lake Road stay and take a 16:15 Sunfish sunset cruise; on Sunday, catch glassy 07:30 morning water for Crescent Island, then cycle Hell’s Gate or relax over a late lunch before driving home.', 'Splitting boat rides between sunset Saturday and sunrise Sunday reveals two totally different moods of Lake Naivasha.', 'Book Saturday morning accommodation early during Easter, August, and December holidays.'),
    ('three-day-rift-valley-itinerary-naivasha-and-nakuru', '3-Day Rift Valley Safari: Lake Naivasha Boat Rides + Lake Nakuru Rhinos', 'LOGISTICS', 'hippo-shore', 'S04', 'Spend Day 1 cruising Lake Naivasha and walking Crescent Island, Day 2 cycling Hell’s Gate and soaking at Olkaria Spa, and Day 3 game-driving Lake Nakuru National Park for black and white rhinos before returning to Nairobi.', 'Lake Naivasha provides the tranquil on-water and on-foot contrast that completes Nakuru’s classic 4x4 park drive.', 'Ideal 3-day itinerary for international visitors with limited time outside Nairobi.'),
    ('rainy-day-backup-plan-for-lake-naivasha-visitors', 'Rainy-Day Backup Plan at Lake Naivasha: Flexible Windows & Sheltered Stops', 'TIME_OF_DAY', 'pelican', 'S01', 'Even in Kenya’s April–May or November rains, Lake Naivasha mornings are frequently dry and calm before afternoon showers roll in. If rain delays your slot, Sunfish shifts your departure without penalty while you enjoy lakeside coffee or Elsamere.', 'Never rush onto choppy lake water during lightning or heavy squalls—highland storms often pass within 45 to 60 minutes.', 'Staying flexible on departure hour lets Captain Peter slot you into the brightest calm gap of the day.'),
    ('mobility-and-accessible-boarding-tips-lake-naivasha', 'Accessible & Gentle Boat Boarding Tips on Lake Naivasha', 'OCCASIONS', 'jetty', 'S07', 'Guests with knee stiffness, balance concerns, or limited walking stamina can still enjoy Lake Naivasha comfortably—just let Captain Peter know upfront so we select the flattest, most stable jetty step and a 60-minute private boat paced gently.', 'Private whole-boat charters allow unhurried boarding with captain hand-assistance and padded bench seating without any pressure from other passengers.', 'If walking Crescent Island feels too strenuous, a 90-minute shoreline wildlife cruise lets you view giraffes and zebras right from the calm boat deck.'),
    ('luggage-and-transit-storage-tips-lake-naivasha-boat-rides', 'Taking a Lake Naivasha Boat Ride While in Transit With Suitcases', 'LOGISTICS', 'shoreline', 'S01', 'Travelling between Nairobi and Masai Mara or Nakuru with full suitcases? Keep heavy luggage locked inside your transfer vehicle at our confirmed monitored jetty parking and carry only your valuables, camera, and water aboard the boat.', 'Private tour drivers stay beside the vehicle while you enjoy your 60-minute wildlife loop or Crescent Island walk.', 'Never leave passports, laptops, or cash unattended in parked vehicles—carry a compact zipped daypack on board.'),
]

ARTICLES = []
for slug, title, cluster, photo, exp_code, direct, p1, p2 in _SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            'Pairing Lake Naivasha’s water experiences with surrounding Rift Valley highlights is simple when departure windows, third-party gate rules, and return boarding pins are coordinated cleanly from the start.',
        ],
        'table': {
            'caption': f'Combo & Itinerary Reference: {title}',
            'headers': ['Key Factor', 'Practical Sunfish Guidance'],
            'rows': [
                ['Ideal Boat Window', '07:30–10:30 EAT (calm water) or 16:00 EAT (sunset)'],
                ['Fee Separation', 'Sunfish boat fare (KES) kept strictly separate from park/sanctuary gates'],
                ['Return Boarding', 'Same confirmed jetty for smooth car/driver handoffs'],
                ['Direct Coordination', 'WhatsApp Captain Peter on +254 742 410 325'],
            ],
        },
        'sections': [
            {
                'heading': 'Practical field advice for a smooth day',
                'paragraphs': [p1, p2],
                'bullets': [
                    'Schedule Lake Naivasha boating early in the morning whenever pairing with midday land parks.',
                    'Verify separate 2027 gate fees (Crescent Island, KWS Hell’s Gate, or Olkaria Spa) before departure.',
                    'Leave comfortable margin before late-afternoon sanctuary last-entry cutoffs (~16:30 EAT).',
                ],
                'links': [('/crescent-island/', 'Crescent Island Hub'), ('/experiences/', 'All Sunfish Boat Rides')],
            },
            {
                'heading': 'How Sunfish Boat Rides Naivasha keeps logistics stress-free',
                'paragraphs': [
                    'Whether you are combining two highlights in a single Nairobi day trip or spacing activities across a relaxed weekend, we confirm exact boating vs waiting minutes in writing before you launch.',
                    'Use our optional Trip Planner or tap WhatsApp directly for immediate captain coordination.',
                ],
                'links': [('/plan-your-ride/', 'Plan Your Ride'), ('/prices/', 'Compare 2027 Prices')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain Peter',
            'text': f'{p1} Tell me your full day’s wish list on +254 742 410 325 and I will help sequence your boat window so nothing feels rushed.',
        },
        'faqs': [
            ('Are Crescent Island or Hell’s Gate entry fees included in the boat fare?', 'No—third-party sanctuary and KWS park fees are always paid directly to each gate by residency category so you never overpay.'),
            ('Can we adjust our departure hour if earlier plans run late?', 'Yes—message Sunfish early on WhatsApp and we will flex private boat times within safe daylight and weather limits.'),
        ],
    })
    ARTICLES.append({
        'slug': slug,
        'title': title,
        'cluster': cluster,
        'captain_slug': 'captain-peter',
        'photo': photo,
        'exp_code': exp_code,
        'direct_answer': direct,
        'body': body,
    })
