from django.contrib import admin
from .models import ArticleSource, Captain, EditorialArticle, FAQ, ReviewSnapshot


class ArticleSourceInline(admin.TabularInline):
    model = ArticleSource
    extra = 0


@admin.register(Captain)
class CaptainAdmin(admin.ModelAdmin):
    list_display = ('public_name', 'role_title', 'languages', 'verified_at', 'is_active')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(EditorialArticle)
class EditorialArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'cluster', 'status', 'public_byline', 'published_at', 'last_reviewed_at')
    list_filter = ('status', 'cluster', 'is_featured')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ArticleSourceInline]


admin.site.register(FAQ)
admin.site.register(ReviewSnapshot)
