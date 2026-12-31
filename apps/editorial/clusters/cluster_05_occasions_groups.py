"""Cluster 05 — Occasions, Families, Groups & Agencies (10 Peter) + Reviews, Ethics & Confidence (10 James)."""
from apps.editorial.renderer import render_sunfish_article

_PETER_SPECS = [
    ('boat-rides-with-babies-and-toddlers-lake-naivasha', 'Taking Babies & Toddlers on a Lake Naivasha Boat Ride: Honest Parent Guide', 'hippo-calf', 'S08', 'Babies and toddlers can enjoy a calm 60-minute morning private cruise on Lake Naivasha when parents book early glassy water (07:30–10:00 EAT), share ages ahead for infant/child life jackets, and remember every child counts toward boat capacity.', 'Bring a sun hat with chin strap, warm fleece layer for morning breeze, snacks, and a carrier if combining a short shoreline walk.'),
    ('multi-generational-family-reunion-boat-cruise-naivasha', 'Planning a Multi-Generational Family Reunion Boat Outing on Lake Naivasha', 'giraffes', 'S12', 'Lake Naivasha bridges ages effortlessly: grandparents stay comfortably seated on a calm private boat while grandkids cheer at surfacing hippos and swooping African fish eagles—zero bumpy off-road jeep jolts required.', 'For extended families of 8 to 20 guests, Sunfish launches coordinated multi-boat convoys so cousins and elders share the same route simultaneously.'),
    ('romantic-sunset-boat-proposal-lake-naivasha', 'Planning a Private Sunset Boat Proposal or Anniversary on Lake Naivasha', 'sunset', 'S06', 'Golden hour across Lake Naivasha’s acacia silhouettes and glowing Rift Valley hills creates an unforgettable private setting for engagements and anniversaries—book a private 75-minute sunset charter so the deck belongs exclusively to the two of you.', 'Message Captain Peter discreetly in advance on +254 742 410 325 if you want a quiet bay stop timed right for sunset photos.'),
    ('birthday-celebration-boat-cruise-lake-naivasha', 'Birthday Boat Rides on Lake Naivasha: Fun, Safe Group Celebration Tips', 'shoreline', 'S07', 'Celebrate a milestone birthday with a private morning wildlife safari or golden-hour sunset cruise followed by lunch at a Moi South Lake Road restaurant—keep celebrations festive yet safe with fitted life jackets and zero single-use litter.', 'Loud portable speakers disturb wild hippos and waterbirds; keeping voices relaxed rewards your group with closer natural wildlife viewing.'),
    ('honeymoon-lake-naivasha-private-boat-escape', 'Honeymoon Lake Naivasha Private Boat Escape: Sunrise vs Sunset Romance', 'sunset', 'S07', 'Newlyweds stopping in Naivasha between Masai Mara and Nairobi love booking an exclusive 90-minute private charter—either misty sunrise water with singing birds or warm twilight reflections over the Eburru hills.', 'Pair your private cruise with a leisurely Crescent Island stroll away from crowded park tracks.'),
    ('chama-and-church-group-lake-naivasha-excursion', 'Chama, Youth & Church Group Lake Naivasha Boat Outings: Easy Logistics', 'jetty', 'S12', 'Organizing 15 to 40 members for a weekend chama or fellowship retreat? Sunfish provides transparent written per-boat quotations, strict 7-guest vessel safety caps, and smooth boarding waves so nobody gets left waiting.', 'Share your group split and preferred morning window 3–5 days ahead for seamless fleet allocation.'),
    ('wedding-guest-weekend-lake-naivasha-boat-excursion', 'Lake Naivasha Destination Wedding Guest Boat Excursions: Seamless Planning', 'giraffes', 'S12', 'Destination weddings along Moi South Lake Road often host a relaxed Saturday morning or Sunday farewell boat safari for out-of-town guests—giving relatives an effortless Kenyan wildlife highlight right beside the wedding venue.', 'Coordinate staggered morning departure waves with Captain Peter so guests return refreshed well before ceremony or brunch start times.'),
    ('travel-agency-and-dmc-quote-only-boat-workflow', 'How Travel Agencies & DMCs Request No-Hold Net Boat Quotes on Lake Naivasha', 'zebras', 'S12', 'Inbound tour operators and DMCs need fast, itemized whole-boat net rates without triggering unwanted reservations or deposits. Sunfish’s Travel Agency Partnerships desk enforces QUOTE_ONLY no-hold protection on every quotation by default.', 'Every agency quote separates KES whole-boat operator fares from third-party Crescent Island tickets (KES/USD) and explicitly states boating vs waiting minutes.'),
    ('corporate-vip-and-diplomatic-private-boat-charter', 'Private Executive & VIP Boat Charters on Lake Naivasha: Discretion & Punctuality', 'shoreline', 'S07', 'Hosting visiting executives, embassy guests, or NGO delegations in Naivasha? Sunfish coordinates punctual private boats, clean safety briefings, confirmed resort or quiet jetty boarding, and clear written invoicing terms.', 'Early 07:30 or late-afternoon 16:00 slots pair neatly with Moi South Lake Road conference agendas.'),
    ('mothers-day-and-holiday-family-boat-rides-naivasha', 'Public Holiday & Long Weekend Boat Rides on Lake Naivasha: Booking Early', 'hippos', 'S08', 'During Easter, Madaraka Day, Mashujaa Day, Jamhuri Day, and December holidays, Lake Naivasha fills rapidly with Nairobi families. Reserving a morning private slot 24–48 hours early secures calm water and fitted child vests.', 'Avoid peak midday shoreline traffic by launching between 07:30 and 09:30 EAT.'),
]

_JAMES_SPECS = [
    ('how-to-read-lake-naivasha-boat-ride-reviews', 'How to Read Lake Naivasha Boat Ride Reviews & Spot Genuine Quality', 'fish-eagles', 'S01', 'When comparing Lake Naivasha boat ride reviews, look past generic five-star praise and check five specifics: fitted adult & child life jackets, honest per-boat vs per-person pricing, unhurried hippo buffers, punctual captains, and transparent Crescent Island fee separation.', 'Reviews that mention calm wildlife approaches and zero surprise jetty surcharges tell you far more than star counts alone.'),
    ('how-to-avoid-unlicensed-roadside-boat-touts-naivasha', 'Avoiding Roadside Boat Touts Along Moi South Lake Road: Smart Visitor Guide', 'jetty', 'S01', 'Uninvited brokers flagging down cars along Moi South Lake Road frequently add hidden commissions or misquote Crescent Island fees. Confirm your licensed captain, exact fare, and boarding pin directly on WhatsApp (+254 742 410 325) before driving down.', 'Meeting your confirmed captain directly at the agreed jetty eliminates pressure tactics and ensures proper safety gear.'),
    ('what-makes-a-great-lake-naivasha-boat-captain', 'What Separates an Experienced Lake Naivasha Boat Captain From a Boat Driver?', 'fish-eagle-flight', 'S02', 'Anyone can steer an outboard across flat water, but an experienced Lake Naivasha captain reads submerged acacia stumps, shifts wind chop early, anticipates hippo pod pathways, and positions the boat quietly for natural light and clear bird calls.', 'Good captains talk clearly during safety briefings, cut engine noise early around wildlife, and never rush your photography.'),
    ('first-time-boat-rider-and-non-swimmer-confidence-guide', 'First-Time Boat Rider or Non-Swimmer? Staying Relaxed on Lake Naivasha', 'pelican', 'S08', 'Many guests who enjoy Lake Naivasha boat safaris cannot swim—and feel completely comfortable once fitted with a proper marine life jacket during calm early-morning hours on a stable flat-bottomed safari hull.', 'Tell Captain James before stepping aboard if anyone feels nervous on water; we keep the pace smooth, stick to sheltered bays, and explain every turn calmly.'),
    ('solo-female-traveller-safety-guide-lake-naivasha-boats', 'Solo Female Traveller Guide to Safe Lake Naivasha Boat Rides', 'shoreline', 'S01', 'Lake Naivasha is welcoming and straightforward for solo female travellers when you book through an established operator with a clear written fare, shared live pin, daytime-only departures, and transparent jetty handoffs.', 'Share your departure time and captain name with your hotel reception or friend, and always travel during daylight operating hours (06:30–18:00 EAT).'),
    ('why-responsible-operators-never-run-night-boat-cruises', 'Why Responsible Lake Naivasha Operators Never Run Night Boat Cruises', 'sunset', 'S06', 'Night boating on Lake Naivasha is unsafe and unethical: hippos move aggressively between water and lakeside grazing lawns after dusk, submerged fever-tree snags become invisible, and rescue visibility drops to zero.', 'Enjoy golden-hour magic safely on a 16:00–17:30 sunset cruise that returns cleanly to the jetty before dark.'),
    ('ethical-wildlife-viewing-pledge-lake-naivasha', 'Ethical Wildlife Viewing on Lake Naivasha: Why Distance Gives Better Sightings', 'hippo-shore', 'S02', 'Chasing hippo pods or revving motors toward perched African fish eagles stresses wildlife and scares animals underwater. Cutting engine speed early and drifting gently lets hippos yawn and eagles stay perched far longer.', 'Great wildlife photography comes from patience and quiet hulls—never from crowding wild animals.'),
    ('why-quiet-boats-see-more-wildlife-on-lake-naivasha', 'Noise, Engine Speed & Wildlife: Why Quiet Boats Spot More Birds & Hippos', 'fish-eagles', 'S10', 'Loud shouting, music speakers, and high-RPM acceleration push shy jacanas, malachite kingfishers, and hippo calves deep into papyrus thickets. Keeping voices low and idling engines unlocks rich natural behaviour.', 'Early morning stillness lets you hear the haunting duet of African fish eagles echoing across calm bays.'),
    ('plastic-free-lake-naivasha-visitor-etiquette', 'Keeping Lake Naivasha Plastic-Free: Simple Boat Passenger Etiquette', 'pelican', 'S01', 'Freshwater Lake Naivasha sustains hippos, fish eagles, and local fishing communities—always secure lightweight plastic bottles, snack wrappers, and sun hats inside zipped bags so sudden lake gusts never blow litter overboard.', 'Every Sunfish boat carries a dry stowage area so every item you bring aboard comes cleanly back to shore.'),
    ('how-to-check-life-jacket-fit-before-boarding', '2-Minute Life-Jacket Fit Check Before Leaving a Lake Naivasha Jetty', 'jetty', 'S08', 'Before your boat pushes off shore, clip every buckle, snug shoulder and waist straps comfortably, and verify the vest cannot lift up past your chin—especially for children, who must wear properly scaled youth jackets rather than loose adult vests.', 'At Sunfish, life-jacket checks are mandatory before departure on every single trip without exception.'),
]

ARTICLES = []
for is_peter, specs in ((True, _PETER_SPECS), (False, _JAMES_SPECS)):
    cap_slug = 'captain-peter' if is_peter else 'captain-james'
    cap_name = 'Captain Peter' if is_peter else 'Captain James'
    cluster = 'OCCASIONS' if is_peter else 'LOCAL_EXPERTISE'
    for slug, title, photo, exp_code, direct, p1 in specs:
        body = render_sunfish_article({
            'intro': [
                direct,
                f'Drawing from daily trips across Lake Naivasha with Sunfish Boat Rides Naivasha, {cap_name} shares straightforward guidance below so your outing runs smoothly from WhatsApp confirmation to return landing.',
            ],
            'table': {
                'caption': f'Key Standards: {title}',
                'headers': ['Standard', 'Sunfish Boat Rides Naivasha Practice'],
                'rows': [
                    ['Lead Captain Focus', f'{cap_name} & Sunfish local crew'],
                    ['Safety Briefing', 'Mandatory fitted adult & child life jackets before launch'],
                    ['Operating Window', 'Daylight only (06:30–18:00 EAT, weather permitting)'],
                    ['Direct Support', '1-tap WhatsApp on +254 742 410 325 (zero form wall)'],
                ],
            },
            'sections': [
                {
                    'heading': 'What makes this outing seamless and memorable',
                    'paragraphs': [
                        p1,
                        'Clear expectations before boarding—exact duration, seated passenger limit, weather check, and separated sanctuary fees—let everyone relax and focus on Lake Naivasha’s wildlife and scenery.',
                    ],
                    'bullets': [
                        'Confirm headcount and children’s ages ahead so suitable life jackets are ready.',
                        'Book calm morning hours whenever young children, first-time boaters, or keen photographers are joining.',
                        'Respect quiet wildlife buffers around hippo pods and shoreline birds.',
                    ],
                    'links': [('/captains/', 'Meet Captains Peter & James'), ('/experiences/', 'Browse Boat Experiences')],
                },
                {
                    'heading': 'Planning directly with our Naivasha desk',
                    'paragraphs': [
                        'Whether you need a private 2-person charter or a coordinated multi-boat group quotation, every Sunfish enquiry is handled directly by our local Naivasha team with zero third-party broker markups.',
                    ],
                    'links': [('/prices/', '2027 Prices & Fees'), ('/travel-agency-partnerships/', 'Travel Agency Partnerships')],
                },
            ],
            'captain_note': {
                'captain_name': cap_name,
                'text': f'{p1} Reach out anytime on +254 742 410 325 and we will tailor the exact boat and timing for your group.',
            },
            'faqs': [
                ('Are life jackets worn throughout the boat ride?', 'Yes—fitted adult and child marine life jackets are provided and worn on open water on every Sunfish trip.'),
                ('Does enquiring automatically reserve or charge us?', 'No—you receive clear availability, boarding pin, and written pricing first, and nothing is booked until you explicitly confirm.'),
            ],
        })
        ARTICLES.append({
            'slug': slug,
            'title': title,
            'cluster': cluster,
            'captain_slug': cap_slug,
            'photo': photo,
            'exp_code': exp_code,
            'direct_answer': direct,
            'body': body,
        })
