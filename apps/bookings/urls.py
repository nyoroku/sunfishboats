from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    # Public optional planner & durable enquiry endpoints
    path('plan-your-ride/', views.PlanYourRideView.as_view(), name='plan_your_ride'),
    path('booking/request/', views.BookingRequestView.as_view(), name='booking_request'),
    path('booking/<str:token>/', views.BookingStatusView.as_view(), name='booking_status'),
    path('quotes/share/<str:share_token>/', views.PrivateQuoteShareView.as_view(), name='private_quote_share'),

    # Protected Staff Lead Inbox, Quote Desk & Operations Dashboard
    path('staff/inbox/', views.staff_inbox_view, name='staff_inbox'),
    path('staff/dashboard/', views.staff_dashboard_view, name='staff_dashboard'),
    path('staff/outbox/retry/', views.staff_retry_outbox_view, name='staff_retry_outbox'),
    path('staff/enquiries/<int:enquiry_id>/', views.staff_enquiry_detail_view, name='staff_enquiry_detail'),
    path('staff/enquiries/<int:enquiry_id>/transition/', views.staff_transition_view, name='staff_transition'),
    path('staff/enquiries/<int:enquiry_id>/quotes/', views.staff_create_quote_view, name='staff_create_quote'),
    path('staff/enquiries/<int:enquiry_id>/confirm/', views.staff_confirm_booking_view, name='staff_confirm'),
    path('staff/enquiries/<int:enquiry_id>/hold/', views.staff_hold_booking_view, name='staff_hold'),
]
