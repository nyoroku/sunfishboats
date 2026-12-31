from django.contrib import admin
from .models import EstimateSnapshot, FXRate, FeeComponent, Tariff


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('option', 'channel', 'currency', 'amount', 'pricing_unit', 'effective_from', 'effective_until', 'approval_status', 'is_active')
    list_filter = ('channel', 'currency', 'approval_status', 'is_active')
    search_fields = ('option__name', 'option__experience__title', 'source_evidence')


@admin.register(FeeComponent)
class FeeComponentAdmin(admin.ModelAdmin):
    list_display = ('stable_key', 'provider_name', 'visitor_category', 'currency', 'adult_amount', 'child_amount', 'effective_until', 'approval_status')
    list_filter = ('recipient', 'visitor_category', 'approval_status', 'is_active')
    search_fields = ('stable_key', 'provider_name', 'service_name')


@admin.register(EstimateSnapshot)
class EstimateSnapshotAdmin(admin.ModelAdmin):
    list_display = ('uuid', 'status', 'pricing_version', 'created_at', 'expires_at')
    readonly_fields = ('uuid', 'pricing_version', 'status', 'inputs_json', 'tariff_ids', 'fee_ids', 'lines_json', 'subtotals_by_recipient', 'subtotals_by_currency', 'warnings_json', 'missing_items_json', 'expires_at', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(FXRate)
