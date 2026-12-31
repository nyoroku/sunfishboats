from django.contrib import admin
from .models import (
    DepartureWindowRule, Experience, ExperienceDetail, ExperienceFAQ,
    ExperienceOption, GBPService, ItineraryStep, PickupOffering,
)


class ExperienceOptionInline(admin.TabularInline):
    model = ExperienceOption
    extra = 0


class ExperienceDetailInline(admin.TabularInline):
    model = ExperienceDetail
    extra = 0


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'category', 'status', 'is_featured_on_home', 'duration_confirmed', 'last_reviewed_at')
    list_filter = ('status', 'category', 'is_featured_on_home', 'duration_confirmed')
    search_fields = ('code', 'title', 'slug')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ExperienceOptionInline, ExperienceDetailInline]


@admin.register(PickupOffering)
class PickupOfferingAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'supplement_amount', 'marketing_permission', 'public_page_enabled', 'last_reviewed_at')
    list_filter = ('status', 'marketing_permission', 'public_page_enabled')
    search_fields = ('name', 'aliases', 'location_area')
    prepopulated_fields = {'slug': ('name',)}


admin.site.register(ExperienceOption)
admin.site.register(ItineraryStep)
admin.site.register(ExperienceFAQ)
admin.site.register(DepartureWindowRule)
admin.site.register(GBPService)
