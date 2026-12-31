"""Core admin registration with audit protections."""
from django.contrib import admin
from .models import AuditEvent, BusinessProfile, ConsentRecord, LaunchPoint


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ('public_name', 'canonical_domain', 'phone_display', 'is_production_verified', 'verified_at')
    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):
        return not BusinessProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LaunchPoint)
class LaunchPointAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_primary', 'status', 'verified_at')
    list_filter = ('status', 'is_primary')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ('subject_reference', 'purpose', 'granted', 'policy_version', 'source_channel', 'recorded_at')
    list_filter = ('purpose', 'granted', 'source_channel')
    search_fields = ('subject_reference',)
    readonly_fields = ('purpose', 'policy_version', 'granted', 'source_channel', 'subject_reference', 'recorded_at')

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'model_name', 'object_id', 'actor', 'actor_role', 'reason')
    list_filter = ('action', 'model_name', 'actor_role')
    search_fields = ('object_id', 'actor', 'reason', 'request_id')
    readonly_fields = (
        'actor', 'actor_role', 'model_name', 'object_id', 'action',
        'reason', 'request_id', 'before_data', 'after_data', 'created_at',
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
