"""Cluster 08 — Photography, Sunrise/Sunset Light & Golden Hour (20 guides — Captain James)."""
from apps.editorial.renderer import render_sunfish_article

_SPECS = [
    ('sunrise-mist-and-reflection-photography-lake-naivasha', 'Sunrise Mist & Mirror Reflections on Lake Naivasha (06:30–08:00 Light Guide)', 'sunset', 'S05', 'Launching at 06:30 EAT captures Lake Naivasha at its most painterly—thin highland mist lifting off glassy freshwater, golden backlight through yellow-barked acacias, and symmetrical reflections of pelicans and distant Rift Valley ridges.', 'Arrive 15 minutes early at the jetty so you are already drifting in position before the sun crests the eastern Kinangop rim.'),
    ('sunset-silhouette-photography-eburru-and-acacias', 'Sunset Silhouette Photography on Lake Naivasha: Acacias, Boats & Hills', 'sunset', 'S06', 'Between 17:00 and 18:00 EAT, low golden rays turn drowned fever trees and the Eburru volcanic skyline into dramatic dark silhouettes against amber and violet clouds—underexpose slightly (-0.7 to -1.0 EV) to protect rich sky colour.', 'Book a private 75-minute sunset boat starting around 16:30 EAT so you enjoy both warm side-lit wildlife and twilight silhouettes before dusk return.'),
    ('best-lenses-for-lake-naivasha-boat-photography', 'Best Camera Lenses for Lake Naivasha Boat Safaris: 100–400 vs 200–600', 'fish-eagle-flight', 'S10', 'A versatile 100–400mm or 150–600mm telephoto zoom handles 85% of Lake Naivasha boat photography—letting you track diving African fish eagles, frame tight hippo yawns from safe distance, and pull back quickly for wide pelican flocks.', 'Carry a second body or phone with a 24–70mm wide view for sweeping Rift Valley sunrise reflections and Crescent Island giraffe landscapes.'),
    ('camera-settings-for-diving-african-fish-eagles', 'Camera Settings for Capturing Diving African Fish Eagles on Lake Naivasha', 'fish-eagle-flight', 'S10', 'Freeze rapid wingbeats and water-spray splashes cleanly using Shutter Priority or Manual + Auto ISO at 1/2000s to 1/3200s, f/5.6–f/6.3, continuous AF-C with bird-eye/zone tracking, and high-speed burst mode.', 'Watch a perched eagle’s body lean forward and head lock onto the water—that two-second tell lets you pre-focus before it launches.'),
    ('smartphone-photography-tips-lake-naivasha-boat-rides', 'Smartphone Photography Tips on Lake Naivasha: Crisp Shots Without DSLR Gear', 'hippos', 'S01', 'Modern iPhone and Android cameras capture stunning Lake Naivasha memories when you tap to lock exposure on bright water highlights, use optical 2x–5x zoom (avoiding grainy digital pinch), brace elbows against your ribs, and shoot during soft morning or sunset light.', 'Keep your phone on a wrist lanyard or waterproof pouch strap whenever leaning near the boat gunwale.'),
    ('circular-polarizer-and-glare-control-on-lake-water', 'Using a Polarizing Filter on Lake Naivasha: Cutting Glare & Deepening Skies', 'shoreline', 'S10', 'A circular polarizer (CPL) cuts harsh midday reflection off freshwater ripples and deepens Rift Valley blues—just remember it costs 1.5–2 stops of light, so remove it at dawn and dusk when fast shutter speeds matter more.', 'Rotate the polarizer ring slowly while looking through the viewfinder to dial in either mirror reflections or transparent submerged detail.'),
    ('shooting-sharp-photos-from-a-moving-safari-boat', 'How to Shoot Tack-Sharp Wildlife Photos From a Gently Rocking Boat', 'fish-eagles', 'S10', 'Forget tall tripods inside a small boat hull—they transmit engine vibration directly into your lens. Instead, rest your telephoto barrel on a compact beanbag across the cushioned bench or hand-hold with image stabilization active and shutter above 1/1000s.', 'Ask Captain James to cut the outboard and hold position quietly when lining up critical telephoto shots.'),
    ('why-capping-photo-boats-at-4-guests-matters', 'Why Capping Photo Boats at 4 Guests Transforms Your Lake Naivasha Shots', 'pelican', 'S10', 'Seven passengers crowded with camera backpacks constantly shift boat trim and block each other’s shooting arcs. Limiting our dedicated photography charter to 4 guests guarantees clean sightlines on both port and starboard sides and minimal hull roll.', 'Each photographer gets a full bench section to lay a second lens safely within reach.'),
    ('low-angle-hippo-portrait-photography-safely', 'Low-Angle Hippo Portraits on Lake Naivasha: Dramatic Framing at Safe Distance', 'hippo-shore', 'S02', 'Because Sunfish safari boats sit relatively close to the waterline, resting your camera near gunwale height with a 300–500mm lens yields intimate eye-level hippo portraits—without ever invading the pod’s safe comfort buffer.', 'Time your shutter bursts as hippos exhale misty spray plumes backlit by early morning sun.'),
    ('crescent-island-giraffe-and-zebra-photography-tips', 'Photographing Giraffes & Zebras on Crescent Island: Composition & Light', 'giraffes', 'S04', 'Walking on foot at Crescent Island lets you compose clean low-angle shots of Rothschild giraffes silhouetted against distant Mount Longonot and Lake Naivasha—arrive between 08:30 and 10:30 EAT before overhead midday shadows harden.', 'Watch background clutter like parked boats or fences—taking two calm steps left or right often turns a snapshot into a gallery frame.'),
    ('exposure-tips-for-bright-white-pelicans-and-egrets', 'Exposing Bright White Pelicans & Egrets Without Blowing Highlights', 'pelican', 'S10', 'Brilliant white pelican feathers against dark papyrus shadows trick automatic camera metering into overexposing highlights. Dial in -0.7 EV exposure compensation (or enable highlight-weighted metering) and shoot RAW to preserve delicate feather texture.', 'Check your histogram blinkies after the first test frame in bright morning sunlight.'),
    ('photographing-rift-valley-storm-clouds-over-naivasha', 'Dramatic Rift Valley Storm Clouds Over Lake Naivasha: Green-Season Drama', 'sunset', 'S05', 'During April–May and November green seasons, towering indigo storm clouds building behind the Aberdares while sunlit acacias glow in the foreground create jaw-dropping high-contrast landscape frames.', 'Always let Captain James call weather safety early—capture dramatic skies from sheltered shoreline bays well before lightning or wind squalls arrive.'),
    ('protecting-camera-gear-from-spray-and-morning-dew', 'Protecting Cameras & Lenses From Lake Spray, Dust & Highland Dew', 'jetty', 'S10', 'Pack a lightweight dry sack, lens rain sleeve, and two clean microfiber cloths inside your camera bag—especially if combining a breezy morning boat ride with dusty afternoon trails at Hell’s Gate.', 'Avoid changing lenses over open spray while the boat is underway; wait until Captain James pauses in a calm leeward bay.'),
    ('cold-morning-battery-and-memory-card-prep-naivasha', 'Cold Highland Mornings at 1,884m: Camera Battery & Storage Prep', 'shoreline', 'S05', 'Pre-dawn temperatures at Lake Naivasha frequently dip to 10–13°C, draining lithium camera batteries faster than expected—keep two spare batteries tucked in an inner fleece pocket and format high-speed UHS-II/CFexpress cards the night before.', 'Fast burst rates during fish-eagle dives fill small SD cards surprisingly quickly.'),
    ('shooting-smooth-video-and-reels-on-lake-naivasha', 'Filming Smooth Travel Video & Reels on a Lake Naivasha Boat Safari', 'hippos', 'S07', 'Shoot 4K at 60fps so you can slow swooping eagles and gentle boat ripples to buttery 24fps/30fps in post, keep phone gimbals tucked against your chest to damp hull bobbing, and capture 5 seconds of clean ambient water and bird audio.', 'Natural fish-eagle calls and water lapping make far better audio than heavy background music.'),
    ('drone-rules-and-wildlife-ethics-lake-naivasha', 'Can You Fly a Drone Over Lake Naivasha or Crescent Island? Rules & Ethics', 'wildebeest', 'S04', 'Kenya Civil Aviation Authority (KCAA) strictly regulates drones—unregistered recreational drones cannot be flown legally without permits, and buzzing low over hippo pods, nesting waterbirds, or Crescent Island wildlife is strictly prohibited.', 'Respectful telephoto photography from the boat deck delivers far richer natural wildlife behaviour without stressing animals.'),
    ('composing-submerged-acacia-skeletons-naivasha', 'Composing Lake Naivasha’s Drowned Fever-Tree Skeletons for Fine Art Shots', 'shoreline', 'S05', 'The pale bleached branches of submerged acacia trees rising out of dark reflective water offer minimalist fine-art compositions—frame lone cormorants or fish eagles using the rule of thirds against misty Rift Valley ridges.', 'Early-morning stillness before 08:00 EAT turns drowned forests into mirror-like monochrome dreams.'),
    ('backlit-papyrus-and-golden-hour-portraits', 'Backlit Papyrus Reeds & Warm Golden-Hour Light on Lake Naivasha', 'sunset', 'S06', 'Positioning the boat with low sun slightly behind feathery papyrus plumes lights each reed stalk like spun gold—an ideal natural backdrop for silhouetted kingfishers, jacanas, and candid traveller portraits.', 'Ask Captain James to swing the bow slowly so golden rim light catches your subject cleanly.'),
    ('post-rain-clarity-and-rainbow-photography-naivasha', 'Post-Rain Clarity & Rift Valley Rainbows Over Lake Naivasha', 'pelican', 'S05', 'Right after a passing highland shower washes dust from the air, Lake Naivasha’s visibility turns razor-sharp and double rainbows frequently arch over the eastern escarpment and Mount Longonot.', 'Keep a rain cover over your lens and step back onto the boat as soon as Captain James gives the all-clear.'),
    ('half-day-lake-naivasha-photography-itinerary', 'Half-Day Lake Naivasha Photography Itinerary: Dawn Boat + Morning Island', 'fish-eagle-flight', 'S10', 'Launch at 06:30 EAT on a private 2-hour birding & wildlife photo boat (max 4 photographers) to nail golden reflections and hunting eagles, then step ashore at Crescent Island from 08:45 to 10:45 EAT for soft-lit giraffes and zebras before midday harshness.', 'Finish with lakeside coffee while backing up RAW files—your whole portfolio captured before lunchtime.'),
]

ARTICLES = []
for slug, title, photo, exp_code, direct, p1 in _SPECS:
    body = render_sunfish_article({
        'intro': [
            direct,
            'Great wildlife photography on Lake Naivasha comes from three things: calm early light, an uncrowded boat deck, and a captain who positions the hull smoothly with the sun at your back.',
        ],
        'table': {
            'caption': f'Photo Shoot Cheat Sheet: {title}',
            'headers': ['Setting / Choice', 'Captain James Field Tip'],
            'rows': [
                ['Golden Light Windows', '06:30–08:45 EAT (sunrise) & 16:30–17:45 EAT (sunset)'],
                ['Recommended Charter', 'Private Photo Boat (max 4 riders w/ gear) or Sunrise/Sunset Boat'],
                ['Action Shutter Baseline', '1/1600s – 1/3200s for birds in flight; 1/500s+ for hippos'],
                ['Direct Booking', 'WhatsApp Captain James via +254 742 410 325'],
            ],
        },
        'sections': [
            {
                'heading': 'On-water shooting technique and boat positioning',
                'paragraphs': [
                    p1,
                    'Always tell your captain before launching whether you prefer front-lit colours or dramatic backlit silhouettes so every quiet drift aligns your lens cleanly with the sun.',
                ],
                'bullets': [
                    'Keep camera straps around your neck and spare gear inside a zipped dry bag.',
                    'Book private charters (capped at 4 photographers with telephoto lenses) so nobody rocks the hull mid-burst.',
                    'Never ask to crowd wildlife—longer glass and quiet idling always produce sharper, calmer natural behaviour.',
                ],
                'links': [('/experiences/birdwatching-and-photography-boat-safari/', 'Birding & Photo Charter (120 min)'), ('/experiences/sunrise-boat-ride/', 'Sunrise Boat Ride')],
            },
            {
                'heading': 'Planning your custom photography departure',
                'paragraphs': [
                    'Sunfish Boat Rides Naivasha welcomes solo photographers, wildlife workshops, and content creators looking for punctual 06:30 AM launches and honest weather communication.',
                ],
                'links': [('/experiences/sunset-boat-ride/', 'Sunset Boat Ride'), ('/gallery/', 'Lake Naivasha Gallery')],
            },
        ],
        'captain_note': {
            'captain_name': 'Captain James',
            'text': f'{p1} Tell me what focal lengths you are bringing when messaging +254 742 410 325 so I position our morning drift for clean backgrounds and soft light.',
        },
        'faqs': [
            ('What time should photographers arrive at the jetty for sunrise?', 'Arrive by 06:15 EAT for a 06:30 launch so you are floating in calm bays as first light hits the water.'),
            ('Can I bring a gimbal or long 600mm lens on a Sunfish boat?', 'Yes—book our private Birdwatching & Photography Safari (capped at 4 guests) for generous deck room and smooth stability.'),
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
