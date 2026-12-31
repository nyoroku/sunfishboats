"""Gates A02, A09, A11, DESIGN01, IMG01: Brand/Contact Leak Scanner, SEO Crawl, JSON-LD, Token Lock & Media Diagnostics."""
import gzip
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings


FORBIDDEN_BRAND_PATTERNS = [
    re.compile(r'novaboatridesnaivasha', re.I),
    re.compile(r'novaboatrider', re.I),
    re.compile(r'velaboatridesnaivasha', re.I),
    re.compile(r'\bsalambo\b', re.I),
    re.compile(r'254701215295'),
    re.compile(r'0701215295'),
    re.compile(r'254743246291'),
    re.compile(r'0743246291'),
    re.compile(r'captain\s+peninah', re.I),
    re.compile(r'captain\s+kennedy', re.I),
    re.compile(r'aizo\s+gateru', re.I),
    re.compile(r'josphat\s+muriuki', re.I),
]

LOCKED_ELECTRIC_TOKENS = (
    '#131218',
    '#6750E8',
    '#C8F04A',
    '#EEF1FF',
    '#FFFFFF',
    '#515266',
    '#DDE1EB',
    '#5138C9',
    '#16734B',
    '#945700',
    '#B42318',
    'Bricolage Grotesque',
    'IBM Plex Sans',
)


class LeakGateSeoAndCraftTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_sunfish_staging', verbosity=0)

    def _public_routes(self):
        return [
            '/',
            '/experiences/',
            '/experiences/classic-lake-naivasha-boat-ride/',
            '/experiences/crescent-island-boat-and-walking-safari/',
            '/experiences/sunset-boat-ride/',
            '/experiences/private-lake-naivasha-boat-safari/',
            '/prices/',
            '/plan-your-ride/',
            '/crescent-island/',
            '/hotel-pickup/',
            '/lake-guide/',
            '/journal/',
            '/journal/lake-naivasha-boat-ride-prices-guide/',
            '/captains/',
            '/captains/captain-peter/',
            '/captains/captain-james/',
            '/gallery/',
            '/about/',
            '/faqs/',
            '/contact/',
            '/travel-agency-partnerships/',
            '/privacy/',
            '/terms/',
            '/booking-policy/',
            '/robots.txt',
            '/sitemap.xml',
            '/activities/index.json',
            '/experiences/classic-lake-naivasha-boat-ride.md',
        ]

    def test_A09_A11_zero_sister_brand_leakage_and_valid_html_seo_jsonld(self):
        for route in self._public_routes():
            with self.subTest(route=route):
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, 200, f'Route {route} returned {resp.status_code}')
                text = resp.content.decode('utf-8', errors='ignore')

                for rx in FORBIDDEN_BRAND_PATTERNS:
                    self.assertIsNone(rx.search(text), f'LEAK: {rx.pattern} found on {route}')

                # Security headers on all responses
                self.assertEqual(resp['X-Content-Type-Options'], 'nosniff')
                self.assertIn('X-Request-ID', resp)

                if not route.endswith(('.txt', '.xml', '.json', '.md')):
                    soup = BeautifulSoup(text, 'html.parser')
                    h1s = soup.find_all('h1')
                    self.assertEqual(len(h1s), 1, f'Expected single H1 on {route}, got {len(h1s)}')
                    canonical = soup.find('link', rel='canonical')
                    self.assertIsNotNone(canonical, f'Missing canonical on {route}')
                    self.assertTrue(canonical['href'].startswith('http'), f'Non-absolute canonical on {route}')

                    # Validate every JSON-LD block parses cleanly
                    ld_blocks = soup.find_all('script', type='application/ld+json')
                    self.assertGreaterEqual(len(ld_blocks), 1, f'Missing JSON-LD on {route}')
                    for block in ld_blocks:
                        parsed = json.loads(block.string)
                        self.assertIn('@context', parsed)
                        # Zero fabricated aggregateRating
                        self.assertNotIn('aggregateRating', json.dumps(parsed))

                    # Full official business name present on every page
                    self.assertIn('Sunfish Boat Rides Naivasha', text)

        # Draft tour S13 must NOT be publicly accessible or indexed
        self.assertEqual(self.client.get('/experiences/hells-gate-and-lake-naivasha-day-trip/').status_code, 404)
        sitemap_xml = self.client.get('/sitemap.xml').content.decode('utf-8')
        self.assertNotIn('hells-gate-and-lake-naivasha-day-trip', sitemap_xml)
        self.assertNotIn('/booking/', sitemap_xml)
        self.assertNotIn('/staff/', sitemap_xml)
        self.assertNotIn('/search/', sitemap_xml)

    def test_A11_static_files_zero_sister_brand_leakage_and_DESIGN01_locked_tokens(self):
        static_root = Path(settings.BASE_DIR) / 'static'
        tokens_css = (static_root / 'css' / 'tokens.css').read_text(encoding='utf-8')
        for tok in LOCKED_ELECTRIC_TOKENS:
            self.assertIn(tok, tokens_css, f'Locked Electric token {tok} missing from tokens.css')

        for path in static_root.rglob('*'):
            if path.is_file() and path.suffix in ('.css', '.js', '.svg', '.json'):
                if 'vendor' in path.parts:
                    continue
                content = path.read_text(encoding='utf-8', errors='ignore')
                for rx in FORBIDDEN_BRAND_PATTERNS:
                    self.assertIsNone(rx.search(content), f'LEAK in static {path.name}: {rx.pattern}')

    def test_IMG01_PERF02_media_variants_and_asset_budgets(self):
        # Verify compressed CSS <= 60 KB, custom motion <= 25 KB, total JS <= 120 KB
        base = Path(settings.BASE_DIR) / 'static'
        css_gz = len(gzip.compress((base / 'css/sunfish-bundle.min.css').read_bytes())) / 1024
        js_custom_gz = len(gzip.compress((base / 'js/sunfish-bundle.min.js').read_bytes())) / 1024
        motion_gz = len(gzip.compress((base / 'js/sunfish-motion.min.js').read_bytes())) / 1024
        htmx_gz = len(gzip.compress((base / 'js/vendor/htmx.min.js').read_bytes())) / 1024
        alpine_gz = len(gzip.compress((base / 'js/vendor/alpine.min.js').read_bytes())) / 1024

        self.assertLessEqual(css_gz, 60.0)
        self.assertLessEqual(motion_gz, 25.0)
        self.assertLessEqual(js_custom_gz + motion_gz + htmx_gz + alpine_gz, 120.0)

        # Verify zero oversized variants > 350 KB and art-directed hero separation
        manifest = json.loads((base / 'images/lake/media_manifest.json').read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(manifest), 10)
        for key, entry in manifest.items():
            for preset, fmt_map in entry['presets'].items():
                for fmt, variants in fmt_map.items():
                    for v in variants:
                        self.assertLessEqual(v['bytes'], 350 * 1024, f'Variant {v["file"]} exceeds 350 KB')

        # Verify homepage hero has separate mobile/desktop <source media=...> and eager fetchpriority="high"
        home_soup = BeautifulSoup(self.client.get('/').content, 'html.parser')
        hero_pic = home_soup.select_one('picture.sf-hero__picture')
        self.assertIsNotNone(hero_pic)
        self.assertIsNotNone(hero_pic.find('source', attrs={'media': '(max-width: 767px)'}))
        self.assertIsNotNone(hero_pic.find('source', attrs={'media': '(min-width: 768px)'}))
        hero_img = hero_pic.find('img')
        self.assertEqual(hero_img.get('loading'), 'eager')
        self.assertEqual(hero_img.get('fetchpriority'), 'high')
        self.assertTrue(hero_img.get('width') and hero_img.get('height'))

    @override_settings(ALLOW_INDEXING=False)
    def test_staging_robots_blocks_all_crawlers(self):
        resp = self.client.get('/robots.txt')
        self.assertIn('Disallow: /', resp.content.decode('utf-8'))
        home = self.client.get('/')
        self.assertEqual(home['X-Robots-Tag'], 'noindex, nofollow')

    @override_settings(ALLOW_INDEXING=True)
    def test_production_robots_exposes_sitemap_and_blocks_private_paths(self):
        body = self.client.get('/robots.txt').content.decode('utf-8')
        self.assertIn('Sitemap:', body)
        self.assertIn('Disallow: /staff/', body)
        self.assertIn('Disallow: /booking/', body)

    def test_health_endpoints_return_minimal_non_sensitive_json(self):
        live = self.client.get('/health/live/')
        ready = self.client.get('/health/ready/')
        self.assertEqual(live.status_code, 200)
        self.assertEqual(ready.status_code, 200)
        self.assertEqual(live.json(), {'status': 'ok'})
        self.assertEqual(ready.json(), {'status': 'ready'})

    @override_settings(DEBUG=True)
    def test_debug_mode_homepage_renders_200_with_live_asset_version(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)

    def test_2027_footer_and_enriched_homepage_sections(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        self.assertIn('&copy; 2027 Sunfish Boat Rides Naivasha', html)
        self.assertIn('Lake Naivasha Boat Ride Quick Facts (2027)', html)
        self.assertIn('Staying at a Lake Naivasha hotel?', html)
        self.assertIn('Crescent Island Game Sanctuary', html)
        self.assertIn('Instant Server-Calculated Estimate', html)
        self.assertIn('Crocodiles in Lake Naivasha?', html)
        self.assertIn('Naivasha Malaria Risk', html)
        self.assertIn('Lake Entrance Fee Myth', html)
        self.assertIn('Nairobi Matatu', html)

        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(len(soup.select('section[aria-labelledby="home-faq-heading"] .sf-faq-item')), 10)
        self.assertGreaterEqual(len(soup.select('.sf-topic-pill')), 12)

    def test_i18n_ten_languages_hreflang_and_arabic_rtl(self):
        expected_phrases = {
            '/': (False, 'Boat Rides'),
            '/sw/': (False, 'Safari za Boti'),
            '/de/': (False, 'Bootsfahrten'),
            '/fr/': (False, 'Balades en bateau'),
            '/es/': (False, 'Paseos en barco'),
            '/it/': (False, 'Gite in barca'),
            '/pt/': (False, 'Passeios de barco'),
            '/nl/': (False, 'Boottochten'),
            '/zh-hans/': (False, '游船行程'),
            '/ar/': (True, 'رحلات القارب'),
        }
        for url, (is_rtl, phrase) in expected_phrases.items():
            with self.subTest(locale_url=url):
                resp = self.client.get(url)
                self.assertEqual(resp.status_code, 200, f'Locale {url} returned {resp.status_code}')
                text = resp.content.decode('utf-8')
                self.assertIn(phrase, text, f'Expected translated phrase "{phrase}" on {url}')
                self.assertIn('&copy; 2027 Sunfish Boat Rides Naivasha', text)
                if is_rtl:
                    self.assertIn('dir="rtl"', text)
                else:
                    self.assertNotIn('dir="rtl"', text)
                self.assertIn('hreflang="x-default"', text)
                self.assertIn('hreflang="sw"', text)
                self.assertIn('hreflang="ar"', text)
                for rx in FORBIDDEN_BRAND_PATTERNS:
                    self.assertIsNone(rx.search(text), f'LEAK: {rx.pattern} found on {url}')

    def test_all_200_original_journal_guides_render_200_with_structured_html_and_zero_leaks(self):
        from apps.editorial.models import EditorialArticle

        guides = list(EditorialArticle.objects.published().select_related('author_captain'))
        self.assertEqual(len(guides), 200)
        self.assertEqual(len({g.slug for g in guides}), 200)
        self.assertEqual(len({g.title.lower() for g in guides}), 200)

        # Verify zero sister-brand leaks & structured HTML across EVERY SINGLE ONE of the 200 guides
        for art in guides:
            blob = f'{art.slug} {art.title} {art.direct_answer} {art.body}'
            self.assertIn('<h2', art.body, f'Missing <h2> section in {art.slug}')
            for rx in FORBIDDEN_BRAND_PATTERNS:
                self.assertIsNone(rx.search(blob), f'LEAK: {rx.pattern} in guide {art.slug}')

        # HTTP render check across 20 representative guides spanning both captains & all clusters
        sampled = guides[::10]
        self.assertEqual(len(sampled), 20)
        for art in sampled:
            with self.subTest(guide=art.slug):
                resp = self.client.get(art.get_absolute_url())
                self.assertEqual(resp.status_code, 200)
                text = resp.content.decode('utf-8')
                self.assertIn('<h2 id="', text)
                self.assertIn('THE SHORT ANSWER', text)
                self.assertIn('IN THIS GUIDE', text)
                self.assertIn('WRITTEN BY SUNFISH CAPTAIN', text)
                self.assertIn('KEEP EXPLORING', text)
                self.assertIn('&copy; 2027 Sunfish Boat Rides Naivasha', text)
                for rx in FORBIDDEN_BRAND_PATTERNS:
                    self.assertIsNone(rx.search(text), f'LEAK: {rx.pattern} in rendered guide {art.slug}')

        # Verify pagination across 200 guides & XML sitemap inclusion
        j1 = self.client.get('/journal/')
        j2 = self.client.get('/journal/?page=2')
        self.assertEqual(j1.status_code, 200)
        self.assertEqual(j2.status_code, 200)
        self.assertEqual(j1.context['paginator'].count, 200)
        self.assertIn('Page 2 of', j2.content.decode('utf-8'))

        sitemap_xml = self.client.get('/sitemap.xml').content.decode('utf-8')
        self.assertGreaterEqual(sitemap_xml.count('/journal/'), 200)

    def test_logo_naivasha_phone_0742410325_and_equal_100_100_captain_split(self):
        from apps.editorial.models import Captain, EditorialArticle

        home = self.client.get('/').content.decode('utf-8')
        self.assertIn('BOAT RIDES NAIVASHA', home)
        self.assertIn('+254 742 410 325', home)
        self.assertIn('wa.me/254742410325', home)
        self.assertIn('Meet Captain Peter &amp; Captain James', home)
        self.assertIn('Browse all 200 guides', home)

        peter = Captain.objects.get(slug='captain-peter')
        james = Captain.objects.get(slug='captain-james')
        self.assertEqual(peter.photo_key, 'captain-peter')
        self.assertEqual(james.photo_key, 'captain-james')

        peter_count = EditorialArticle.objects.published().filter(author_captain=peter, captain_review_consent=True).count()
        james_count = EditorialArticle.objects.published().filter(author_captain=james, captain_review_consent=True).count()
        self.assertEqual(peter_count, 100)
        self.assertEqual(james_count, 100)

        for slug, expected_name in (('captain-peter', 'Captain Peter'), ('captain-james', 'Captain James')):
            cap_resp = self.client.get(f'/captains/{slug}/')
            self.assertEqual(cap_resp.status_code, 200)
            cap_html = cap_resp.content.decode('utf-8')
            self.assertIn(f'Field Guides by {expected_name} (100)', cap_html)
            self.assertIn(f'{slug}-card_4_3', cap_html)

            j_resp = self.client.get(f'/journal/?captain={slug}')
            self.assertEqual(j_resp.status_code, 200)
            self.assertEqual(j_resp.context['paginator'].count, 100)
            self.assertEqual(len(j_resp.context['articles']), 18)
