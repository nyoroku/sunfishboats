"""Cluster 06 — Wildlife, Hippos & Freshwater Ecology of Lake Naivasha (20 guides — Captain James)."""
from apps.editorial.renderer import render_sunfish_article

_SPECS = [
    ('hippo-pod-behaviour-morning-vs-afternoon-naivasha', 'Hippo Pod Behaviour on Lake Naivasha: Morning vs Afternoon Sightings', 'hippos', 'S02', 'Lake Naivasha’s hippos graze on lush shoreline grass overnight and return to sheltered bays at dawn—making 06:30–10:00 EAT prime time to watch relaxed pods surfacing, grunting, and resting before midday heat sends them deeper.', 'By late afternoon around 16:30–17:30 EAT, pods stir again in anticipation of dusk grazing—creating atmospheric sunset silhouettes from a safe boat distance.'),
    ('safe-hippo-viewing-distances-lake-naivasha', 'Safe Hippo Viewing Distances: How Skilled Captains Read Hippo Body Language', 'hippo-shore', 'S02', 'Hippos are powerful territorial mammals, yet viewing them from a boat is completely safe when captains maintain generous water buffers, cut engine speed early, avoid blocking deep-water escape routes, and never edge between mothers and calves.', 'Warning signs like repeated ear-flicking, head-tossing, or loud explosive honks tell an experienced captain to drift smoothly back right away.'),
    ('spotting-baby-hippos-ethically-lake-naivasha', 'Spotting Baby Hippos on Lake Naivasha: Extra Distance & Calm Drifting', 'hippo-calf', 'S08', 'Hippo mothers are fiercely protective of tiny pink-grey calves resting beside them in shallow papyrus coves. Giving nursery pods extra distance and turning off the outboard lets families observe calves safely with binoculars or zoom lenses.', 'Never ask a captain to edge closer to a calf for a smartphone shot—ethical spacing keeps both guests and wildlife safe.'),
    ('why-lake-naivasha-is-freshwater-in-rift-valley', 'Why Is Lake Naivasha Freshwater While Neighbouring Rift Valley Lakes Are Salty?', 'shoreline', 'S01', 'Unlike alkaline soda lakes Nakuru, Elementaita, and Bogoria, Lake Naivasha stays fresh because underground volcanic seepage constantly drains mineral salts out beneath the basin while cool mountain rivers replenish clean rainwater.', 'That freshwater chemistry allows papyrus reeds, water lilies, tilapia, hippos, and African fish eagles to flourish side by side.'),
    ('river-malewa-and-gilgil-freshwater-inflows-naivasha', 'River Malewa & River Gilgil: The Lifelines Feeding Lake Naivasha', 'pelican', 'S02', 'Roughly 80 to 90 percent of Lake Naivasha’s surface inflow arrives via the River Malewa descending from the Aberdare Range and Kinangop plateau, supplemented by the River Gilgil from the north.', 'Healthy highland forest cover in the Aberdares directly governs Lake Naivasha’s seasonal water clarity and shoreline levels.'),
    ('submerged-acacia-fever-trees-and-rising-lake-levels', 'Drowned Fever-Tree Forests: Why Lake Naivasha’s Water Level Has Risen', 'sunset', 'S05', 'Over the past decade, heightened Rift Valley rainfall and tectonic hydrology raised Lake Naivasha substantially, flooding historic lakeside acacia groves and creating surreal skeletal tree perches beloved by cormorants and fish eagles.', 'Because submerged tree trunks sit just below the waterline near old shores, navigating with a local captain who knows safe channels is essential.'),
    ('floating-papyrus-islands-lake-naivasha-ecology', 'Floating Papyrus Islands on Lake Naivasha: Natural Filters & Bird Havens', 'fish-eagles', 'S10', 'Lush mats of Cyperus papyrus drift across Lake Naivasha with shifting afternoon winds, acting as living bio-filters that trap silt and shelter purple herons, jacanas, black crakes, and juvenile fish.', 'Captains read wind direction carefully so drifting papyrus islands never block narrow lagoon exits.'),
    ('water-hyacinth-and-wetland-health-lake-naivasha', 'Water Hyacinth on Lake Naivasha: Seasonal Patches & Navigation Impact', 'shoreline', 'S01', 'Floating green mats of water hyacinth gather along windward bays depending on seasonal gusts and rainfall. While small edges attract jacanas and egrets, dense mats can temporarily block certain hotel jetties.', 'Sunfish monitors shoreline hyacinth drift daily so your boarding point stays clear and open.'),
    ('black-and-white-colobus-monkeys-lake-naivasha-shore', 'Spotting Black-and-White Colobus Monkeys in Lake Naivasha’s Acacia Canopy', 'giraffes', 'S02', 'Tall yellow-barked Acacia xanthophloea (fever trees) ringing Moi South Lake Road—especially around Elsamere and Crater Lake—shelter troops of striking black-and-white guereza colobus monkeys leaping effortlessly between branches.', 'Watch the treetops along quiet wooded bays during morning cruises as troops warm up in the early sun.'),
    ('defassa-waterbuck-and-shoreline-antelopes-naivasha', 'Defassa Waterbuck, Impala & Shoreline Antelopes Around Lake Naivasha', 'waterbuck', 'S04', 'Shaggy-coated Defassa waterbuck stay faithfully close to Lake Naivasha’s marshy grass margins, identifiable by their solid white rump patch rather than a ring—often visible both from the boat deck and on foot at Crescent Island.', 'Look for graceful impala herds and Thomson’s gazelles sharing open pastures just inland from the reeds.'),
    ('rothschild-giraffes-of-crescent-island-conservation', 'Rothschild Giraffes on Crescent Island: Walking Safely Near Gentle Giants', 'giraffes', 'S04', 'Crescent Island shelters graceful giraffes accustomed to calm walkers—offering extraordinary eye-level appreciation of their height and browsing habits when visitors stay quiet, move slowly, and keep at least 15–20 metres clear.', 'Never feed, touch, or block a giraffe’s path between acacia trees.'),
    ('plains-zebras-and-wildebeest-grazing-crescent-island', 'Plains Zebras & Wildebeest on Crescent Island: Grazing Behaviour Up Close', 'zebras', 'S04', 'Herds of Burchell’s (plains) zebras and blue wildebeest share Crescent Island’s open savanna with almost constant mutual alertness—zebras rely on sharp vision and crisp barks while wildebeest graze calmly alongside them.', 'Morning walks between 09:00 and 11:30 EAT catch herds actively feeding in soft side light.'),
    ('african-buffalo-sightings-near-lake-naivasha-swamps', 'Are There Cape Buffalo Around Lake Naivasha? Where & How to View Safely', 'hippos-grazing', 'S02', 'Small herds of Cape buffalo occasionally graze quiet marshy fringes and private conservancies bordering Lake Naivasha—always view them strictly from the safety of your boat deck or inside a vehicle, never approaching on foot.', 'From open water, buffalo grazing along papyrus edges make dramatic Rift Valley safari sightings.'),
    ('louisiana-crayfish-and-tilapia-lake-naivasha-food-web', 'Tilapia, Common Carp & Crayfish: The Underwater Food Web of Lake Naivasha', 'fish-eagle-flight', 'S02', 'Introduced common carp, black bass, tilapia, and freshwater crayfish form the abundant underwater prey base that sustains Lake Naivasha’s remarkable density of African fish eagles, great white pelicans, cormorants, and pied kingfishers.', 'Early morning calm lets you watch fish eagles plunge talons-first to snatch carp right near the surface.'),
    ('why-hippos-graze-hotel-lawns-at-night-naivasha', 'Why Lake Naivasha Hippos Graze Hotel Lawns After Sunset (Evening Safety)', 'hippos-grazing', 'S08', 'Hippos spend daylight resting in Lake Naivasha to protect sensitive skin from UV sun, then emerge at dusk to eat up to 40 kg of short grass per night—which is why Moi South Lake Road resorts escort guests with torches after dark.', 'Always follow your hotel’s evening escort policy and never walk alone toward the lakeshore after sunset.'),
    ('volcanic-geology-of-crescent-island-and-lake-naivasha', 'Volcanic Origins of Lake Naivasha & Crescent Island’s Sunken Crater Rim', 'wildebeest', 'S04', 'Crescent Island gets its curved shape from being the partially submerged rim of an ancient volcanic crater on Lake Naivasha’s eastern floor—surrounded by younger Rift Valley volcanoes including Mount Longonot, Olkaria, and Eburru.', 'Cruising into the calm inner bay of the crescent gives visitors a vivid natural lesson in East African rift geology.'),
    ('lake-oloidien-alkaline-basin-and-flamingo-visits', 'Lake Oloidien: Lake Naivasha’s Neighbouring Alkaline Basin & Flamingos', 'pelican', 'S07', 'Separated from southwestern Lake Naivasha by a narrow low-lying isthmus that occasionally merges during high-water cycles, Lake Oloidien develops milder salinity that periodically draws pink ribbons of lesser flamingos.', 'Ask Captain James about recent flamingo movement if you plan to drive past Kongoni after your boat cruise.'),
    ('ramsar-wetland-conservation-status-lake-naivasha', 'Lake Naivasha as a Ramsar Wetland of International Importance', 'fish-eagles', 'S10', 'Designated under the international Ramsar Convention in 1995, Lake Naivasha’s papyrus wetlands serve as a critical East African breeding ground and migratory stopover for hundreds of resident and Palearctic waterbird species.', 'Supporting ethical, low-wake boat operators helps protect fragile floating reedbeds and nesting colonies.'),
    ('seasonal-water-clarity-and-algae-cycles-naivasha', 'Seasonal Water Colour & Clarity on Lake Naivasha: What Changes After Rain', 'shoreline', 'S05', 'After heavy Aberdare rains, River Malewa carries warm highland silt that turns northern channels tea-coloured for several days, while drier months settle into deep reflective cobalt and emerald tones ideal for sunrise photography.', 'Regardless of seasonal water tint, hippos, pelicans, and fish eagles remain active along shoreline bays year-round.'),
    ('quiet-engine-drift-technique-wildlife-safaris', 'The Quiet-Engine Drift: How Sunfish Captains Approach Wildlife Calmly', 'hippos', 'S02', 'Instead of motoring right up to a hippo pod or perched eagle, Sunfish captains gauge wind direction, throttle down 60–80 metres away, and let momentum glide the boat silently into viewing range.', 'With engine rumble gone, guests hear water lapping, hippos exhaling, and kingfishers chattering overhead.'),
]

ARTICLES = []
for slug, title, photo, exp_code, direct, p1 in _SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            'Understanding Lake Naivasha’s freshwater ecology transforms a scenic ride into a deeply memorable natural-history safari. Below, Captain James breaks down what to look for from the water.',
        ],
        'table': {
            'caption': f'Field Ecology Snapshot: {title}',
            'headers': ['Observation Factor', 'Captain James Field Guidance'],
            'rows': [
                ['Best Observation Hours', '06:30–10:30 EAT (peak activity & calm reflections)'],
                ['Viewing Ethics', 'Idle-speed approach, zero chasing, safe water buffer'],
                ['Helpful Gear', '8x42 binoculars, sun hat, light morning windbreaker'],
                ['Recommended Route', 'Classic 60-min, Extended 90-min, or 120-min Birding Safari'],
            ],
        },
        'sections': [
            {
                'heading': 'What to watch for from your Sunfish boat',
                'paragraphs': [
                    p1,
                    'Because Lake Naivasha is an open, unfenced Rift Valley ecosystem, every morning unfolds differently—patrolling calm papyrus coves patiently always beats speeding across open middle water.',
                ],
                'bullets': [
                    'Scan shoreline shadows and partially submerged acacia trees rather than open deep water.',
                    'Keep voices low once the captain eases engine speed near hippos or waterbirds.',
                    'Remember wildlife sightings are never artificially staged or guaranteed—authentic wild encounters are what make Lake Naivasha special.',
                ],
                'links': [('/experiences/hippo-and-wildlife-boat-safari/', 'Hippo & Wildlife Safari (90 min)'), ('/captains/captain-james/', 'Captain James Profile')],
            },
            {
                'heading': 'Booking a wildlife-focused boat safari',
                'paragraphs': [
                    'For unhurried wildlife observation, book a 90-minute private wildlife boat or early-morning 120-minute birding & photography charter with Captain James via WhatsApp (+254 742 410 325).',
                ],
                'links': [('/experiences/', 'Compare All Safaris'), ('/prices/', 'View 2027 Rates')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain James',
            'text': f'{p1} Tell me what wildlife interests your group most before we untie from the jetty and I will steer us into the quietest bays for the morning light.',
        },
        'faqs': [
            ('Are wildlife sightings guaranteed on Lake Naivasha?', 'Hippos and abundant waterbirds live in Lake Naivasha year-round and appear on almost every trip, though as an ethical wild-ecosystem operator we never guarantee specific animal behaviour.'),
            ('Is a 60-minute or 90-minute cruise better for wildlife?', 'Sixty minutes covers core hippo pods comfortably, while 90 minutes lets us cut the engine longer in quieter papyrus bays.'),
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
