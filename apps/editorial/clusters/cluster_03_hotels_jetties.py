"""Cluster 03 — Lakeside Hotels, Resorts, Camps & Jetty Boarding (20 guides — Captain Peter)."""
from apps.editorial.renderer import render_sunfish_article

_HOTEL_SPECS = [
    ('lake-naivasha-sopa-resort-boat-ride-guide', 'Boat Rides From Lake Naivasha Sopa Resort: Jetty Access & Wildlife Tips', 'Lake Naivasha Sopa Resort', 'Moi South Lake Road', 'giraffes', 'S04', 'Sopa Resort sits along wide acacia lawns on Moi South Lake Road where giraffes and waterbuck frequently graze right outside cottages. Boarding directly vs via the nearest confirmed jetty depends on current seasonal lake levels and property permission.'),
    ('enashipai-resort-and-spa-boat-ride-guide', 'Boat Rides From Enashipai Resort & Spa: Planning Your Lake Safari', 'Enashipai Resort & Spa', 'Moi South Lake Road (near town)', 'shoreline', 'S07', 'Enashipai Resort & Spa is one of Naivasha’s premier conference and family resorts right off Moi South Lake Road. Confirm current jetty access or quick shoreline transfer with Sunfish before your morning or post-meeting sunset cruise.'),
    ('lake-naivasha-resort-boat-ride-boarding-guide', 'Boat Rides From Lake Naivasha Resort: Family & Corporate Charters', 'Lake Naivasha Resort', 'Moi South Lake Road', 'hippos', 'S12', 'Located on expansive landscaped grounds along Moi South Lake Road, Lake Naivasha Resort is a favourite for weekend families and corporate retreats pairing conference sessions with private Sunfish wildlife cruises.'),
    ('sawela-lodges-naivasha-boat-ride-guide', 'Boat Rides From Sawela Lodges Naivasha: Crescent Island & Sunset Trips', 'Sawela Lodges', 'Moi South Lake Road', 'sunset', 'S06', 'Sawela Lodges sits minutes from Lake Naivasha’s southern shore along Moi South Lake Road, making morning hippo safaris, Crescent Island walks, and sunset lake rides an easy addition to any weekend stay.'),
    ('lake-naivasha-simba-lodge-boat-ride-guide', 'Boat Rides From Lake Naivasha Simba Lodge: Wildlife & Birding Access', 'Lake Naivasha Simba Lodge', 'Moi South Lake Road', 'fish-eagles', 'S02', 'Simba Lodge’s quiet lakeside gardens sit right beside active waterbird and hippo corridors along Moi South Lake Road—ideal for early 07:00 AM birdwatching or private family cruises.'),
    ('muthu-lake-naivasha-country-club-boat-ride-guide', 'Boat Rides From Lake Naivasha Country Club: Heritage Shore Departures', 'Lake Naivasha Country Club', 'Moi South Lake Road', 'pelican', 'S04', 'One of the Rift Valley’s historic lakeside properties, Lake Naivasha Country Club sits conveniently close to Crescent Island crossing routes—check current shoreline depth with Sunfish for direct lawn-jetty or nearest launch options.'),
    ('lake-naivasha-crescent-camp-boat-ride-guide', 'Boat Rides From Lake Naivasha Crescent Camp: Quick Crescent Island Access', 'Lake Naivasha Crescent Camp', 'Moi South Lake Road', 'zebras', 'S04', 'Positioned directly along the scenic southern shoreline near Crescent Island, Lake Naivasha Crescent Camp guests enjoy short boat transit times to both hippo resting bays and the walking sanctuary.'),
    ('naivasha-kongoni-lodge-boat-ride-guide', 'Boat Rides From Naivasha Kongoni Lodge: South-West Basin & Lake Oloidien', 'Naivasha Kongoni Lodge', 'Kongoni / Moi South Lake Road', 'hippo-shore', 'S07', 'Set near the quieter southwestern corner of the basin close to Lake Oloidien and Hell’s Gate, Kongoni Lodge guests easily combine a morning Sunfish boat safari with afternoon geothermal or park visits.'),
    ('elsamere-conservation-centre-boat-ride-guide', 'Boat Rides Near Elsamere Conservation Centre: High Tea & Lake Safari Combo', 'Elsamere Conservation Centre', 'Moi South Lake Road', 'fish-eagle-flight', 'S02', 'The former home of Joy Adamson, Elsamere sits beneath yellow fever trees full of black-and-white colobus monkeys. Pair a morning Sunfish hippo and fish-eagle cruise with Elsamere’s museum and afternoon tea.'),
    ('chui-lodge-oserengoni-lake-naivasha-boat-guide', 'Private Boat Charters for Chui Lodge & Oserengoni Wildlife Sanctuary Guests', 'Chui Lodge (Oserengoni)', 'Moi South Lake Road', 'shoreline', 'S07', 'Guests staying at luxury Chui Lodge or Kiangazi House inside Oserengoni Wildlife Sanctuary can arrange private, unhurried Sunfish boat charters timed cleanly around private game drives.'),
    ('kiboko-luxury-camp-naivasha-vs-tsavo-boat-guide', 'Kiboko Luxury Camp Naivasha (Not Tsavo!): Private Boat Ride Guide', 'Kiboko Luxury Camp', 'Moi South Lake Road', 'hippos', 'S07', 'Note for planners: Kiboko Luxury Camp is an intimate tented camp right on Lake Naivasha’s Moi South Lake Road—completely separate from Kiboko camps near Tsavo East on the Mombasa highway. Confirm private lakeside boat transfers directly with Sunfish.'),
    ('great-rift-valley-lodge-lake-naivasha-boat-guide', 'Staying at Great Rift Valley Lodge? Planning Your Lake Naivasha Boat Ride', 'Great Rift Valley Lodge', 'North Lake / Eburru Ridge', 'sunset', 'S04', 'Perched high on the Eburru Ridge overlooking the entire basin, Great Rift Valley Lodge is roughly 35–45 minutes by road down to Moi South Lake Road jetties—worth an early morning drive for calm boat safaris and Crescent Island walks.'),
    ('fishermans-camp-naivasha-boat-ride-guide', 'Boat Rides From Fisherman’s Camp Naivasha: Budget & Backpacker Guide', 'Fisherman’s Camp', 'Moi South Lake Road', 'pelican', 'S01', 'A beloved lakeside camping and banda hangout under towering acacia trees, Fisherman’s Camp sits minutes from Hell’s Gate and convenient boarding points for shared or private Sunfish boat safaris.'),
    ('camp-carnelleys-naivasha-boat-ride-guide', 'Boat Rides From Camp Carnelley’s Naivasha: Lazybones Lunch & Lake Cruise', 'Camp Carnelley’s', 'Moi South Lake Road', 'shoreline', 'S01', 'Popular for relaxed eco-bandas and its lively Lazybones restaurant, Camp Carnelley’s pairs naturally with a 09:00 AM Sunfish wildlife cruise followed by a long shaded lakeside lunch.'),
    ('crayfish-camp-naivasha-boat-ride-guide', 'Boat Rides From Crayfish Camp Naivasha: Group & Family Lake Trips', 'Crayfish Camp', 'Moi South Lake Road', 'hippo-calf', 'S08', 'Crayfish Camp along Moi South Lake Road welcomes weekend families and Nairobi friend groups—pair a stay or Sunday lunch with a fitted-life-jacket morning safari with Captain Peter.'),
    ('crater-lake-tented-camp-and-game-sanctuary-boat-guide', 'Combining Crater Lake Sanctuary With a Lake Naivasha Boat Safari', 'Crater Lake Tented Camp', 'Western Basin (past Kongoni)', 'giraffes', 'S04', 'Nestled beside an emerald volcanic crater lake west of Lake Naivasha, Crater Lake guests drive 20–30 minutes back along Moi South Lake Road to launch a freshwater hippo and Crescent Island boat adventure.'),
    ('karagita-public-beach-boarding-and-arrival-guide', 'Karagita Beach Area Boat Boarding: Safe Meeting & Arrival Tips', 'Karagita Beach Corridor', 'Moi South Lake Road', 'jetty', 'S01', 'The Karagita corridor along Moi South Lake Road sits 10–15 minutes from Naivasha Town and is one of the lake’s busiest public access zones. Always confirm your exact Sunfish meeting pin and captain contact on WhatsApp (+254 742 410 325) to bypass roadside confusion.'),
    ('naivasha-airbnb-and-self-catering-cottage-boat-guide', 'Staying in a Naivasha Airbnb or Holiday Cottage? Easy Boat Ride Planning', 'Naivasha Self-Catering Villas & Airbnbs', 'South & North Lake Estates', 'shoreline', 'S07', 'Self-catering lakeside villas and Airbnbs around Naivasha rarely have commercial boat docks—message Sunfish with your estate name and Captain Peter sends the closest confirmed public boarding jetty pin.'),
    ('best-lakeside-hotels-for-sunrise-boat-rides-naivasha', 'Best Areas to Stay Around Lake Naivasha for Early Sunrise Boat Rides', 'Moi South Lake Road Corridor', 'Lake Naivasha Southern Shore', 'sunset', 'S05', 'To step onto a 06:30 or 07:00 AM sunrise boat without an early highway commute, stay along Moi South Lake Road between Enashipai and Elsamere—putting confirmed launch points 5 to 15 minutes from your door.'),
    ('how-seasonal-lake-levels-affect-hotel-jetty-boarding', 'Why Lake Naivasha Water Levels Affect Direct Hotel Jetty Boarding', 'All Lakeside Properties', 'Lake Naivasha Basin', 'jetty', 'S01', 'Because Lake Naivasha’s water level has risen and shifted significantly in recent years, some historic hotel piers sit submerged or behind reeds. Sunfish checks real-time shoreline conditions before promising direct lawn boarding—honesty before you pack.'),
]

ARTICLES = []
for slug, title, prop_name, area, photo, exp_code, direct in _HOTEL_SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            f'Sunfish Boat Rides Naivasha never invents unverified hotel-jetty partnerships. Instead, Captain Peter confirms live shoreline depth, property gate rules, and the closest smooth launch point for guests at {prop_name} before you step outside.',
        ],
        'table': {
            'caption': f'Boarding & Logistics Snapshot: {prop_name}',
            'headers': ['Planning Detail', 'Guidance for Guests'],
            'rows': [
                ['Property / Area', f'{prop_name} ({area})'],
                ['Boarding Mode', 'Verified live per seasonal lake depth & property permission'],
                ['Recommended Launch', '07:00–10:30 EAT (calm water) or 16:00 EAT (sunset)'],
                ['Direct Confirmation', 'WhatsApp Sunfish on +254 742 410 325 with room/group size'],
            ],
        },
        'sections': [
            {
                'heading': f'How boarding works when staying at {prop_name}',
                'paragraphs': [
                    f'Depending on current lake levels and {prop_name}’s shoreline access policy on your travel date, Sunfish coordinates either direct lakeside boarding (where approved) or a short, straightforward meet at the closest confirmed Moi South Lake Road jetty.',
                    'Checking access a day ahead prevents morning surprises—especially if your party includes young children, grandparents, or camera gear.',
                ],
                'bullets': [
                    f'Share "{prop_name}", your travel date, and total guests via our Hotel Pickup Checker or WhatsApp.',
                    'Confirm whether you want a 60-minute wildlife cruise, a 90-minute hippo safari, or a Crescent Island walk.',
                    'Ask whether any property day-visitor or parking fee applies if friends are joining from outside.',
                ],
                'links': [('/hotel-pickup/', 'Check All 13 Hotel Pickup Listings'), ('/prices/', 'View 2027 Boat Prices')],
            },
            {
                'heading': 'Best boat rides to pair with your stay',
                'paragraphs': [
                    'Early risers staying near the water get effortless access to mirror-calm 07:00–09:00 AM cruises when African fish eagles hunt and hippo pods linger near papyrus bays.',
                    'If you have checked out at 10:00 AM before driving back to Nairobi, a 10:30 AM boat safari + Crescent Island walk fills late morning smoothly before lakeside lunch.',
                ],
                'links': [('/experiences/', 'Explore All Boat Rides'), ('/crescent-island/', 'Crescent Island Guide')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain Peter',
            'text': f'Water levels around {area} shift from season to season. Send me your stay dates at {prop_name} on +254 742 410 325 and I will confirm the cleanest, driest boarding spot for your group.',
        },
        'faqs': [
            (f'Can Sunfish pick us up directly from {prop_name}?', f'Direct jetty boarding at {prop_name} depends on live lake depth and property permission on your date—we confirm exact access or the nearest 5–10 minute jetty upfront.'),
            ('Does our boat return us to the same boarding point?', 'Yes—all standard Sunfish rides return your party to the same confirmed jetty unless a different drop-off is arranged ahead of time.'),
        ],
    })
    ARTICLES.append({
        'slug': slug,
        'title': title,
        'cluster': 'LOGISTICS',
        'captain_slug': 'captain-peter',
        'photo': photo,
        'exp_code': exp_code,
        'direct_answer': direct,
        'body': body,
    })
