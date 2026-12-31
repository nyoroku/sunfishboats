from django.contrib import admin
from .models import (
    DeliveryAttempt, Enquiry, EnquiryActivity, FollowUpTask,
    OutboxEvent, PaymentRecord, QuoteLine, QuoteRevision, ReservationHold, WebsiteIntent,
)


class QuoteLineInline(admin.TabularInline):
    model = QuoteLine
    extra = 0


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('reference', 'segment', 'intent_type', 'hold_permission', 'stage', 'contact_name', 'assigned_to', 'created_at')
    list_filter = ('segment', 'intent_type', 'hold_permission', 'stage', 'source_channel')
    search_fields = ('reference', 'contact_name', 'agency_name_raw', 'agent_reference')
    readonly_fields = ('reference', 'access_token', 'submission_key', 'payload_hash', 'version', 'created_at', 'updated_at')


@admin.register(QuoteRevision)
class QuoteRevisionAdmin(admin.ModelAdmin):
    list_display = ('enquiry', 'revision_number', 'status', 'overtime_status', 'valid_until', 'issued_at')
    list_filter = ('status', 'overtime_status', 'is_rate_exception')
    inlines = [QuoteLineInline]


@admin.register(OutboxEvent)
class OutboxEventAdmin(admin.ModelAdmin):
    list_display = ('event_id', 'event_type', 'status', 'attempt_count', 'next_retry_at', 'delivered_at')
    list_filter = ('status', 'event_type')


admin.site.register(EnquiryActivity)
admin.site.register(FollowUpTask)
admin.site.register(ReservationHold)
admin.site.register(PaymentRecord)
admin.site.register(DeliveryAttempt)
admin.site.register(WebsiteIntent)
