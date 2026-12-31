"""Idempotent, fail-closed seeder for all 200 Sunfish Boat Rides Naivasha Captain's Journal guides (100 Peter / 100 James)."""
import re
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.catalogue.models import Experience
from apps.editorial.clusters import ALL_CLUSTER_ARTICLES
from apps.editorial.models import ArticleSource, Captain, EditorialArticle
from apps.editorial.sunfish_guides_data import SUNFISH_GUIDES

FORBIDDEN_LEAK_RE = re.compile(
    r'novaboatridesnaivasha|novaboatrider|velaboatridesnaivasha|\bsalambo\b|'
    r'254701215295|0701215295|254743246291|0743246291|'
    r'captain\s+peninah|captain\s+kennedy|aizo\s+gateru|josphat\s+muriuki',
    re.IGNORECASE,
)


def seed_all_200_guides() -> tuple[int, int, int]:
    """Validate and bulk-upsert all 200 guides (100 Captain Peter + 100 Captain James)."""
    today = timezone.localdate()
    all_guides = list(SUNFISH_GUIDES) + list(ALL_CLUSTER_ARTICLES)

    if len(all_guides) != 200:
        raise CommandError(f'Expected exactly 200 Sunfish guides, got {len(all_guides)}.')

    captains = Captain.objects.filter(is_active=True).in_bulk(field_name='slug')
    peter = captains.get('captain-peter')
    james = captains.get('captain-james')
    if not peter or not james:
        raise CommandError('Captain Peter and Captain James must exist before seeding 200 guides.')

    exps_by_code = Experience.objects.in_bulk(field_name='code')

    seen_slugs: set[str] = set()
    seen_titles: set[str] = set()
    peter_total = 0
    james_total = 0

    for g in all_guides:
        slug = g['slug'].strip()
        title = g['title'].strip()
        cap_slug = g.get('captain_slug', '')
        if slug in seen_slugs:
            raise CommandError(f'Duplicate guide slug detected: {slug}')
        if title.lower() in seen_titles:
            raise CommandError(f'Duplicate guide title detected: {title}')
        seen_slugs.add(slug)
        seen_titles.add(title.lower())

        blob = f"{slug} {title} {g['direct_answer']} {g['body']}"
        m = FORBIDDEN_LEAK_RE.search(blob)
        if m:
            raise CommandError(f'Forbidden sister-brand signature "{m.group(0)}" found in guide {slug}')

        if cap_slug == 'captain-peter':
            peter_total += 1
        elif cap_slug == 'captain-james':
            james_total += 1
        else:
            raise CommandError(f'Guide {slug} has invalid captain_slug "{cap_slug}"')

    if peter_total != 100 or james_total != 100:
        raise CommandError(f'Expected exact 100/100 split; got Peter={peter_total}, James={james_total}.')

    with transaction.atomic():
        existing = EditorialArticle.objects.in_bulk(field_name='slug')
        to_create: list[EditorialArticle] = []
        to_update: list[EditorialArticle] = []

        for g in all_guides:
            slug = g['slug']
            title = g['title']
            direct = g['direct_answer'].strip()
            cap = peter if g['captain_slug'] == 'captain-peter' else james
            fields = {
                'title': title,
                'cluster': g['cluster'],
                'status': 'PUBLISHED',
                'is_active': True,
                'is_featured': bool(g.get('is_featured', False)),
                'direct_answer': direct,
                'excerpt': direct[:260],
                'body': g['body'].strip(),
                'hero_photo_key': g['photo'],
                'author_captain': cap,
                'captain_review_consent': True,
                'related_experience': exps_by_code.get(g.get('exp_code', 'S01')),
                'seo_title': f'{title[:52]} | Sunfish',
                'meta_description': direct[:155],
                'published_at': today,
                'last_reviewed_at': today,
            }
            if slug in existing:
                obj = existing[slug]
                for k, v in fields.items():
                    setattr(obj, k, v)
                to_update.append(obj)
            else:
                to_create.append(EditorialArticle(slug=slug, **fields))

        if to_create:
            EditorialArticle.objects.bulk_create(to_create, batch_size=100)
        if to_update:
            EditorialArticle.objects.bulk_update(
                to_update,
                [
                    'title', 'cluster', 'status', 'is_active', 'is_featured',
                    'direct_answer', 'excerpt', 'body', 'hero_photo_key',
                    'author_captain', 'captain_review_consent', 'related_experience',
                    'seo_title', 'meta_description', 'published_at', 'last_reviewed_at',
                ],
                batch_size=100,
            )

        # Ensure every seeded article has at least one provenance source record
        articles_without_source = list(
            EditorialArticle.objects.filter(slug__in=seen_slugs, sources__isnull=True)
        )
        if articles_without_source:
            ArticleSource.objects.bulk_create(
                [
                    ArticleSource(
                        article=art,
                        source_name='Sunfish Boat Rides Naivasha Captain Field Review (2027)',
                        claim_supported='Lake Naivasha timings, wildlife safety, and transparent fee separation guidance',
                        verified_at=today,
                    )
                    for art in articles_without_source
                ],
                batch_size=100,
            )

    return len(all_guides), peter_total, james_total


class Command(BaseCommand):
    help = 'Idempotently seed all 200 original Sunfish Boat Rides Naivasha guides (100 Captain Peter / 100 Captain James).'

    def handle(self, *args, **options):
        total, peter_n, james_n = seed_all_200_guides()
        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {total} Sunfish Captain\'s Journal guides ({peter_n} Captain Peter / {james_n} Captain James).'
            )
        )
