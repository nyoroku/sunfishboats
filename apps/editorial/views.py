"""Editorial views: Captain's Journal (Vela-style TOC & Captain Authorship) & Captain Profiles (Peter & James)."""
import re

from django.utils.html import strip_tags
from django.utils.text import slugify
from django.views.generic import DetailView, ListView

from apps.core.identity import build_canonical_url
from apps.editorial.models import Captain, EditorialArticle
from apps.seo.schema import build_article_graph_json, build_collection_graph_json

H2_PATTERN = re.compile(r'<h2(?P<attrs>[^>]*)>(?P<inner>.*?)</h2>', re.IGNORECASE | re.DOTALL)


def _inject_heading_anchors(html_body: str) -> tuple[str, list[dict]]:
    """Parse <h2> tags in structured HTML body, add stable id anchors, and return (html, toc)."""
    toc: list[dict] = []
    used_ids: set[str] = set()

    def _replace(match):
        attrs = match.group('attrs') or ''
        inner = match.group('inner') or ''
        title = strip_tags(inner).strip()
        if not title:
            return match.group(0)
        base_id = slugify(title)[:64] or f'section-{len(toc) + 1}'
        hid = base_id
        suffix = 2
        while hid in used_ids:
            hid = f'{base_id}-{suffix}'
            suffix += 1
        used_ids.add(hid)
        toc.append({'id': hid, 'title': title})
        if 'id=' in attrs.lower():
            return match.group(0)
        return f'<h2 id="{hid}"{attrs}>{inner}</h2>'

    anchored = H2_PATTERN.sub(_replace, html_body or '')
    return anchored, toc


class JournalListView(ListView):
    model = EditorialArticle
    template_name = 'editorial/journal_list.html'
    context_object_name = 'articles'
    paginate_by = 18

    def get_queryset(self):
        qs = EditorialArticle.objects.published().select_related('related_experience', 'author_captain').order_by('-is_featured', '-published_at', 'title')
        cluster = (self.request.GET.get('cluster') or '').strip()
        captain_slug = (self.request.GET.get('captain') or '').strip()
        if cluster in dict(EditorialArticle.CLUSTER_CHOICES):
            qs = qs.filter(cluster=cluster)
        if captain_slug:
            qs = qs.filter(author_captain__slug=captain_slug, captain_review_consent=True)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        captains = list(Captain.objects.filter(is_active=True).order_by('order', 'name'))
        for cap in captains:
            cap.guide_count = EditorialArticle.objects.published().filter(author_captain=cap, captain_review_consent=True).count()
        ctx['clusters'] = [('', 'All topics')] + list(EditorialArticle.CLUSTER_CHOICES)
        ctx['current_cluster'] = (self.request.GET.get('cluster') or '').strip()
        ctx['captains'] = captains
        ctx['current_captain'] = (self.request.GET.get('captain') or '').strip()
        ctx['active_captain_obj'] = next((c for c in captains if c.slug == ctx['current_captain']), None)
        ctx['all_guides_total'] = EditorialArticle.objects.published().count()
        ctx['page_schema_json'] = build_collection_graph_json(
            build_canonical_url('/journal/'),
            "Captain's Journal — Lake Naivasha Guides | Sunfish Boat Rides Naivasha",
            list(ctx['articles']),
            [('Home', '/'), ("Captain's Journal", '/journal/')],
        )
        return ctx


class JournalDetailView(DetailView):
    model = EditorialArticle
    template_name = 'editorial/journal_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return EditorialArticle.objects.published().select_related('related_experience', 'author_captain').prefetch_related('sources')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        anchored_body, toc = _inject_heading_anchors(self.object.body)
        ctx['article_body'] = anchored_body
        ctx['article_toc'] = toc

        author_cap = (
            self.object.author_captain
            if self.object.captain_review_consent and self.object.author_captain_id and self.object.author_captain.is_publicly_verified
            else None
        )
        peer_cap = (
            Captain.objects.filter(is_active=True).exclude(pk=author_cap.pk).order_by('order').first()
            if author_cap
            else None
        )
        ctx['verified_author_captain'] = author_cap
        ctx['verified_reviewer_captain'] = peer_cap
        ctx['author_guide_count'] = (
            EditorialArticle.objects.published().filter(author_captain=author_cap, captain_review_consent=True).count()
            if author_cap
            else 0
        )

        # Related articles: prioritize same captain / same cluster
        same_captain = list(
            EditorialArticle.objects.published()
            .exclude(pk=self.object.pk)
            .filter(author_captain=author_cap)[:2]
        ) if author_cap else []
        exclude_pks = [self.object.pk] + [a.pk for a in same_captain]
        others = list(EditorialArticle.objects.published().exclude(pk__in=exclude_pks)[:4 - len(same_captain)])
        ctx['related_articles'] = same_captain + others
        ctx['page_schema_json'] = build_article_graph_json(self.object)
        return ctx


class CaptainListView(ListView):
    model = Captain
    template_name = 'editorial/captain_list.html'
    context_object_name = 'captains'

    def get_queryset(self):
        return Captain.objects.filter(is_active=True).prefetch_related('experiences').order_by('order', 'name')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        for cap in ctx['captains']:
            cap.guide_count = EditorialArticle.objects.published().filter(author_captain=cap, captain_review_consent=True).count()
        return ctx


class CaptainDetailView(DetailView):
    model = Captain
    template_name = 'editorial/captain_detail.html'
    context_object_name = 'captain'

    def get_queryset(self):
        return Captain.objects.filter(is_active=True).prefetch_related('experiences', 'authored_articles')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        authored = list(
            EditorialArticle.objects.published()
            .filter(author_captain=self.object, captain_review_consent=True)
            .order_by('-is_featured', '-published_at', 'title')
        )
        ctx['captain_experiences'] = list(self.object.experiences.filter(status='PUBLISHED', is_active=True).order_by('order')[:6])
        ctx['authored_articles'] = authored[:12]
        ctx['authored_articles_total'] = len(authored)
        return ctx
