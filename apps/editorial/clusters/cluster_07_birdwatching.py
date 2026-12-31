"""Cluster 07 — Birdwatching & Over 400 Bird Species of Lake Naivasha (20 guides — Captain James)."""
from apps.editorial.renderer import render_sunfish_article

_SPECS = [
    ('african-fish-eagle-spotting-guide-lake-naivasha', 'African Fish Eagle Spotting Guide on Lake Naivasha: Calls, Perches & Swoops', 'fish-eagle-flight', 'S10', 'With its snow-white head, chestnut belly, and ringing throw-back call, the African fish eagle is Lake Naivasha’s signature raptor—most active between 06:30 and 09:30 EAT perched high on dead shoreline acacias scanning for surface carp.', 'Listen first, then look high: a calling pair almost always reveals an unobstructed perch overlooking calm morning water.'),
    ('great-white-vs-pink-backed-pelicans-lake-naivasha', 'Great White vs Pink-Backed Pelicans on Lake Naivasha: Easy ID Tips', 'pelican', 'S10', 'Both great white pelicans (large snowy flocks fishing cooperatively in sweeping semicircles) and smaller, dustier-grey pink-backed pelicans (solitary perchers in shoreline acacias) live side by side across Lake Naivasha.', 'Watch shallow coves at sunrise when great white pelicans plunge their bright orange pouches in synchronized rhythm.'),
    ('pied-and-malachite-kingfishers-lake-naivasha', 'Pied, Malachite & Giant Kingfishers of Lake Naivasha: Where to Look', 'fish-eagles', 'S10', 'Three stunning kingfisher species patrol Lake Naivasha’s reedy bays: hovering black-and-white pied kingfishers, jewel-bright purple-and-turquoise malachite kingfishers perched inches above water, and hefty spotted giant kingfishers.', 'Slow boat drifts along papyrus edges reveal tiny malachite kingfishers that motorboats zooming past completely miss.'),
    ('african-jacana-lily-trotter-lake-naivasha-guide', 'African Jacana ("Lily-Trotter"): Watching Them Walk on Water Lilies', 'shoreline', 'S10', 'Equipped with impossibly long spindly toes that distribute body weight across floating leaves, chestnut-and-white African jacanas stride effortlessly across Lake Naivasha’s sheltered water-lily and hyacinth fringes.', 'Look carefully during wetter months to spot devoted male jacanas escorting tiny striped chicks across floating vegetation.'),
    ('cormorants-and-african-darter-snakebird-naivasha', 'Reed Cormorants, White-Breasted Cormorants & African Darters on Lake Naivasha', 'pelican', 'S02', 'Partially submerged acacia branches along Lake Naivasha serve as sunlit drying racks for hundreds of cormorants and slender-necked African darters ("snakebirds") spreading dark wings wide to dry after underwater dives.', 'Notice how the African darter’s spear-straight bill and sinuous S-shaped neck distinguish it immediately from hook-billed cormorants.'),
    ('grey-crowned-cranes-lake-naivasha-wetlands', 'Spotting Endangered Grey-Crowned Cranes Around Lake Naivasha Marshes', 'fish-eagles', 'S10', 'Kenya’s regal, golden-tufted grey-crowned cranes forage in damp sedge meadows bordering Lake Naivasha—look for pairs dancing or calling softly near quiet northern and southwestern marsh fringes at dawn.', 'Always observe cranes quietly from open water so pairs continue foraging undisturbed.'),
    ('goliath-purple-and-grey-herons-lake-naivasha', 'Goliath, Purple & Grey Herons: Lake Naivasha’s Patient Shoreline Stalkers', 'shoreline', 'S10', 'Lake Naivasha hosts Africa’s tallest heron—the towering maroon-and-slate Goliath heron—alongside sleek purple herons hidden in dense papyrus and widespread grey and black-headed herons stalking shallow bays.', 'Because herons freeze motionless for minutes before striking, scanning slowly with 8x42 binoculars along reed edges pays huge rewards.'),
    ('sacred-glossy-and-hadada-ibis-lake-naivasha', 'Sacred, Glossy & Hadada Ibis Around Lake Naivasha Shorelines', 'pelican', 'S02', 'Curved-billed African sacred ibis (white with black head and plumes), iridescent bronze-green glossy ibis, and famously loud Hadada ibis probe muddy Lake Naivasha margins throughout the morning.', 'Hadada ibis deliver Naivasha’s unmistakable dawn alarm call as flocks lift off lakeside fever trees.'),
    ('black-crake-and-papyrus-reed-skulkers-naivasha', 'Black Crakes, Moorhens & Secretive Papyrus Skulkers of Lake Naivasha', 'shoreline', 'S10', 'Look closely at the very waterline of floating papyrus beds to spot jet-black crakes flashing bright lime-yellow bills and red legs, plus African swamphens, common moorhens, and red-knobbed coots.', 'Early-morning quiet drifts give shy rail species confidence to step right out onto open reed shelves.'),
    ('african-spoonbills-and-egyptian-geese-naivasha', 'African Spoonbills & Egyptian Geese Along Lake Naivasha’s Mudflats', 'pelican', 'S02', 'Watch shallow coves for gleaming white African spoonbills sweeping flattened bills side-to-side through murky water, often alongside noisy chestnut-ringed Egyptian geese guarding broods of goslings.', 'Low morning sun turns spoonbills’ red faces and legs brilliant against dark papyrus shadows.'),
    ('palearctic-migratory-birds-lake-naivasha-october-march', 'Migratory Birds on Lake Naivasha (October – March): Northern Visitors', 'fish-eagle-flight', 'S10', 'Every October through March, Lake Naivasha’s 400+ species tally swells with Palearctic migrants escaping northern winter—including marsh sandpipers, wood sandpipers, ruff, yellow wagtails, ospreys, and European bee-eaters.', 'Serious birders visiting Kenya between November and February should book a dedicated 2-hour early-morning boat charter.'),
    ('spectacled-and-spekes-weaver-colonies-naivasha', 'Lively Weaver Bird Colonies Hanging Over Lake Naivasha Water', 'fish-eagles', 'S10', 'Overhanging yellow-barked acacias along Lake Naivasha burst with woven spherical nests built by bustling colonies of Speke’s, golden-backed, and spectacled weavers chattering non-stop above the waterline.', 'Building over water protects weaver chicks from land snakes and monitor lizards—a classic Rift Valley survival strategy.'),
    ('hamerkop-and-giant-nests-lake-naivasha', 'Hamerkops & Their Giant Tree-Fork Nests Along Lake Naivasha', 'shoreline', 'S02', 'Named for its distinctive anvil-shaped head profile, the chocolate-brown hamerkop stalks frogs along quiet Lake Naivasha margins and constructs colossal dome-shaped stick nests sturdy enough to support a human adult.', 'Ask Captain James to point out active hamerkop nests tucked into lakeside acacia forks.'),
    ('ospreys-and-african-marsh-harriers-naivasha', 'Ospreys & African Marsh Harriers Gliding Over Lake Naivasha Reeds', 'fish-eagle-flight', 'S10', 'Alongside resident African fish eagles, watch low over floating papyrus beds for buoyant African marsh harriers quartering systematically for frogs and, during northern winter months, visiting ospreys plunging from high above open water.', 'Contrasting the buoyant harrier flight with heavy fish-eagle wingbeats is a favourite highlight for raptor enthusiasts.'),
    ('first-time-birdwatcher-checklist-lake-naivasha', 'First-Time Birdwatcher’s 20-Species Checklist for Lake Naivasha', 'pelican', 'S10', 'You do not need an ornithology degree to enjoy Lake Naivasha’s birdlife—even complete beginners regularly spot 20 to 35 unmistakable species in a single 90-minute morning boat ride.', 'Start with the “Easy Ten”: African fish eagle, great white pelican, pied kingfisher, malachite kingfisher, African jacana, grey heron, Goliath heron, sacred ibis, Egyptian goose, and reed cormorant.'),
    ('serious-birding-2-hour-boat-route-lake-naivasha', 'Dedicated 2-Hour Birding Boat Route on Lake Naivasha (Max 4 Birders)', 'fish-eagle-flight', 'S10', 'Sunfish’s specialized 120-minute Birdwatching & Photography Safari launches at 06:30–07:00 EAT and caps occupancy at 4 guests so birders can sweep binoculars and telephoto lenses smoothly in every direction across papyrus, mudflat, and drowned-forest zones.', 'Tell Captain James your target lifer species before launch so we prioritize the exact micro-habitats where they feed.'),
    ('best-binoculars-for-lake-naivasha-boat-birding', 'Best Binoculars for Lake Naivasha Boat Rides: 8x42 vs 10x42 Explained', 'fish-eagles', 'S10', 'On a gently rocking boat hull, 8x42 binoculars beat 10x42 for almost every birder—offering a wider field of view to track swooping eagles, steadier hand-held viewing, and brighter dawn light gathering.', 'Use a padded neck strap and keep lens caps tethered so nothing drops onto wet boat floorboards.'),
    ('lake-naivasha-birding-calendar-dry-vs-wet-months', 'Lake Naivasha Birding Calendar: Dry Months vs Green Season Sightings', 'pelican', 'S10', 'Lake Naivasha delivers superb birding all twelve months: January–March combines dry sunny skies with northern migrants; April–June showcases vibrant breeding plumage; July–October brings concentrated dry-season shorebirds; November–December welcomes returning migrants.', 'Early morning departures remain the single biggest multiplier for species totals in every month of the year.'),
    ('birding-on-crescent-island-vs-from-the-boat', 'Birdwatching From the Boat vs On Foot at Crescent Island: Why Do Both', 'giraffes', 'S04', 'Your Sunfish boat unlocks aquatic specialists (jacanas, darters, kingfishers, pelicans, fish eagles), while stepping ashore on Crescent Island adds terrestrial Rift Valley species such as hoopoes, superb starlings, lilac-breasted rollers, and grey-backed fiscals.', 'Combining a 60-minute morning boat loop with a 90-minute island walk easily crosses 50+ bird species before lunch.'),
    ('ethical-birdwatching-and-nesting-colony-etiquette', 'Ethical Birdwatching on Lake Naivasha: Protecting Nesting Colonies & Chicks', 'shoreline', 'S10', 'Never ask a boat captain to push into active heronries, flush roosting cormorants for dramatic take-off photos, or play loud audio playback near nesting territories—calm observation from respectful distance preserves Lake Naivasha’s avian richness.', 'At Sunfish Boat Rides Naivasha, conservation ethics always come before a rushed photograph.'),
]

ARTICLES = []
for slug, title, photo, exp_code, direct, p1 in _SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            'With more than 400 recorded species across papyrus lagoons, submerged fever-tree perches, and open freshwater bays, Lake Naivasha is one of East Africa’s most rewarding boat-based birding destinations.',
        ],
        'table': {
            'caption': f'Birding Field Card: {title}',
            'headers': ['Field Element', 'Captain James Recommendation'],
            'rows': [
                ['Peak Activity Window', '06:30 – 09:30 EAT (calm air & clear bird calls)'],
                ['Best Vessel Setup', 'Private Birding & Photo Boat (120 min, max 4 guests w/ gear)'],
                ['Suggested Optics', '8x42 binoculars + 100–400mm / 200–600mm lens'],
                ['Direct Booking', 'WhatsApp Captain James via +254 742 410 325'],
            ],
        },
        'sections': [
            {
                'heading': 'How to spot and enjoy these birds from the water',
                'paragraphs': [
                    p1,
                    'Drifting quietly with the outboard switched off lets shy shoreline species step back into view within seconds—keeping sun behind your shoulder makes iridescent plumage pop.',
                ],
                'bullets': [
                    'Launch at 06:30 or 07:00 EAT before midday glare and afternoon breezes pick up.',
                    'Keep movements slow inside the boat so perched kingfishers and herons hold position.',
                    'Share your birding wish list before departure so Captain James maps the right coves.',
                ],
                'links': [('/experiences/birdwatching-and-photography-boat-safari/', 'Birdwatching & Photo Safari (120 min)'), ('/captains/captain-james/', 'Captain James Profile')],
            },
            {
                'heading': 'Pairing birding with Crescent Island or a family ride',
                'paragraphs': [
                    'Even mixed groups where only one or two travellers are keen birders love Lake Naivasha—everyone enjoys hippos and soaring eagles while birders tick dozens of waterbirds effortlessly.',
                ],
                'links': [('/experiences/', 'All Lake Naivasha Rides'), ('/prices/', 'Compare 2027 Rates')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain James',
            'text': f'{p1} Tell me if you are chasing specific Rift Valley species when you message +254 742 410 325—early morning is pure magic on these bays.',
        },
        'faqs': [
            ('How many bird species can we see on one morning boat ride?', 'Casual observers typically spot 20–35 waterbird species in 60–90 minutes, while keen birders on a 2-hour morning boat often log 45–60+ species.'),
            ('Why is the birdwatching & photography boat capped at 4 guests?', 'Capping occupancy at 4 riders gives every birder and photographer unobstructed 360-degree sightlines, elbow room for optics, and a steadier hull.'),
        ],
    })
    ARTICLES.append({
        'slug': slug,
        'title': title,
        'cluster': 'WILDLIFE',
        'captain_slug': 'captain-james',
        'photo': photo,
        'exp_code': exp_code,
        'direct_answer': direct,
        'body': body,
    })
