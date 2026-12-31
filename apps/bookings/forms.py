"""Forms for explicit web enquiries, optional B2B agency requests, and staff manual capture."""
import re
import uuid
from django import forms
from django.utils import timezone

from apps.catalogue.models import Experience, ExperienceOption, PickupOffering


class PublicEnquiryForm(forms.Form):
    """Only used when a visitor explicitly chooses 'Send an enquiry' needing a staff reply."""

    submission_key = forms.UUIDField(widget=forms.HiddenInput, required=False, initial=uuid.uuid4)
    website_hp = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off', 'aria-hidden': 'true', 'class': 'sr-only'}),
    )

    segment = forms.ChoiceField(choices=[('B2C', 'Leisure Guest'), ('B2B_AGENCY', 'Travel Agency')], initial='B2C', required=False, widget=forms.HiddenInput)
    intent_type = forms.ChoiceField(
        choices=[
            ('BOOKING_REQUEST', 'Check availability & request booking (no boat reserved yet)'),
            ('QUOTE_ONLY', 'Request quotation only — do not reserve or hold a boat'),
        ],
        initial='BOOKING_REQUEST',
        required=False,
    )

    experience = forms.ModelChoiceField(
        queryset=Experience.objects.none(),
        required=False,
        empty_label='Custom / Not sure yet',
    )
    option = forms.ModelChoiceField(queryset=ExperienceOption.objects.none(), required=False, empty_label='Best option for my party')
    pickup = forms.ModelChoiceField(queryset=PickupOffering.objects.none(), required=False, empty_label='Meet at launch / select hotel (optional)')
    custom_pickup_note = forms.CharField(max_length=200, required=False)

    preferred_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    preferred_time_window = forms.CharField(max_length=80, required=False, initial='Morning (08:30–10:30)')
    adults = forms.IntegerField(min_value=1, max_value=200, initial=2)
    children = forms.IntegerField(min_value=0, max_value=100, initial=0, required=False)
    infants = forms.IntegerField(min_value=0, max_value=50, initial=0, required=False)
    visitor_category = forms.ChoiceField(
        choices=[
            ('CITIZEN', 'Kenyan Citizen'),
            ('EA_CITIZEN', 'East African Citizen'),
            ('RESIDENT', 'Kenya Resident'),
            ('AFRICAN_CITIZEN', 'African Citizen'),
            ('NON_RESIDENT', 'International / Non-Resident'),
        ],
        initial='CITIZEN',
        required=False,
    )
    requested_currency = forms.ChoiceField(choices=[('KES', 'KES'), ('USD', 'USD')], initial='KES', required=False)
    private_requested = forms.BooleanField(required=False, initial=True)

    contact_name = forms.CharField(max_length=150)
    contact_phone = forms.CharField(max_length=50, required=False)
    contact_email = forms.EmailField(required=False)
    private_notes = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))

    consent_enquiry_reply = forms.BooleanField(
        required=True,
        label='I agree that Sunfish Boat Rides Naivasha may contact me regarding this enquiry.',
        error_messages={'required': 'Please confirm that our team may reply to your enquiry.'},
    )
    consent_marketing = forms.BooleanField(
        required=False,
        label='Optional: send me seasonal Lake Naivasha updates (not required).',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['experience'].queryset = Experience.objects.published().order_by('order', 'code')
        self.fields['option'].queryset = ExperienceOption.objects.filter(is_active=True).order_by('order', 'pk')
        self.fields['pickup'].queryset = PickupOffering.objects.filter(is_active=True).order_by('order', 'name')
        for name, field in self.fields.items():
            if not isinstance(field.widget, (forms.CheckboxInput, forms.HiddenInput)):
                css = 'sf-textarea' if isinstance(field.widget, forms.Textarea) else (
                    'sf-select' if isinstance(field.widget, forms.Select) else 'sf-input'
                )
                field.widget.attrs['class'] = css

    def clean_website_hp(self):
        if (self.cleaned_data.get('website_hp') or '').strip():
            raise forms.ValidationError('Unable to submit form.')
        return ''

    def clean_preferred_date(self):
        d = self.cleaned_data.get('preferred_date')
        if d and d < timezone.localdate():
            raise forms.ValidationError('Preferred travel date cannot be in the past.')
        return d

    def clean_contact_phone(self):
        phone = (self.cleaned_data.get('contact_phone') or '').strip()
        if phone:
            digits = re.sub(r'\D', '', phone)
            if len(digits) < 9 or len(digits) > 15:
                raise forms.ValidationError('Enter a valid international phone or WhatsApp number (9–15 digits).')
        return phone

    def clean(self):
        cd = super().clean()
        if not cd.get('contact_phone') and not cd.get('contact_email'):
            self.add_error('contact_phone', 'Provide at least one reachable phone/WhatsApp number or email address for our reply.')
        opt = cd.get('option')
        exp = cd.get('experience')
        if opt and exp and opt.experience_id != exp.id:
            self.add_error('option', 'Selected option does not belong to the chosen experience.')
        cd['children'] = cd.get('children') or 0
        cd['infants'] = cd.get('infants') or 0
        cd['segment'] = cd.get('segment') or 'B2C'
        cd['intent_type'] = cd.get('intent_type') or 'BOOKING_REQUEST'
        cd['visitor_category'] = cd.get('visitor_category') or 'CITIZEN'
        cd['requested_currency'] = cd.get('requested_currency') or 'KES'
        return cd


class AgencyQuoteRequestForm(PublicEnquiryForm):
    """Optional travel agency / tour operator quote composer (defaults strictly to QUOTE_ONLY / no hold)."""

    agency_name_raw = forms.CharField(max_length=200, required=False, label='Agency / Tour Operator Name')
    agent_reference = forms.CharField(max_length=100, required=False, label='Agent File / Quote Reference (optional)')
    itinerary_scenic_cruise = forms.BooleanField(required=False, initial=True, label='Private scenic wildlife cruise')
    itinerary_island_landing = forms.BooleanField(required=False, initial=True, label='Official Crescent Island Game Sanctuary landing')
    itinerary_same_jetty_return = forms.BooleanField(required=False, initial=True, label='Same-jetty boat return')
    itinerary_walk_wait = forms.BooleanField(required=False, initial=True, label='Include boat wait during sanctuary walk')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['segment'].initial = 'B2B_AGENCY'
        self.fields['intent_type'].initial = 'QUOTE_ONLY'
        self.fields['visitor_category'].initial = 'NON_RESIDENT'

    def clean(self):
        cd = super().clean()
        cd['segment'] = 'B2B_AGENCY'
        cd['intent_type'] = cd.get('intent_type') or 'QUOTE_ONLY'
        cd['itinerary_flags'] = {
            'scenic_cruise': bool(cd.get('itinerary_scenic_cruise')),
            'island_landing': bool(cd.get('itinerary_island_landing')),
            'same_jetty_return': bool(cd.get('itinerary_same_jetty_return')),
            'walk_wait': bool(cd.get('itinerary_walk_wait')),
        }
        return cd
