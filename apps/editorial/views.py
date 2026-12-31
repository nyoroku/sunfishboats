"""Editorial views: Captain's Journal & Verified Captain Profiles (Peter & James)."""
from django.views.generic import DetailView, ListView

from apps.core.identity import build_canonical_url
from apps.editorial.models import Captain, EditorialArticle
from apps.seo.schema import build_article_graph_json, build_collection_graph_json


class JournalListView(ListView):
    model = EditorialArticle
    template_name = 'editorial/journal_list.html'
    context_object_name = 'articles'
    paginate_by = 12

    def get_queryset(self):
        qs = EditorialArticle.objects.published().select_related('related_experience', 'author_captain').order_by('-is_featured', '-published_at')
        cluster = (self.request.GET.get('cluster') or '').strip()
        if cluster in dict(EditorialArticle.CLUSTER_CHOICES):
            qs = qs.filter(cluster=cluster)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['clusters'] = [('', 'All guides')] + list(EditorialArticle.CLUSTER_CHOICES)
        ctx['current_cluster'] = (self.request.GET.get('cluster') or '').strip()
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
        ctx['related_articles'] = list(EditorialArticle.objects.published().exclude(pk=self.object.pk)[:3])
        ctx['page_schema_json'] = build_article_graph_json(self.object)
        return ctx


class CaptainListView(ListView):
    model = Captain
    template_name = 'editorial/captain_list.html'
    context_object_name = 'captains'

    def get_queryset(self):
        return Captain.objects.filter(is_active=True).prefetch_related('experiences').order_by('order', 'name')


class CaptainDetailView(DetailView):
    model = Captain
    template_name = 'editorial/captain_detail.html'
    context_object_name = 'captain'

    def get_queryset(self):
        return Captain.objects.filter(is_active=True).prefetch_related('experiences', 'authored_articles')
