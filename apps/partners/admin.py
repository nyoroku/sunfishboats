from django.contrib import admin
from .models import PartnerContact, PartnerOrganization


class PartnerContactInline(admin.TabularInline):
    model = PartnerContact
    extra = 0


@admin.register(PartnerOrganization)
class PartnerOrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization_type', 'status', 'relationship_owner', 'preferred_currency', 'verified_at')
    list_filter = ('status', 'organization_type')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [PartnerContactInline]
