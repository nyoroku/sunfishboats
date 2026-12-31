"""Editorial models: Captains (Peter & James), Captain's Journal, Sources, FAQs, and Verified Reviews."""
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import slugify


class Captain(models.Model):
    """Real Sunfish captain profile (Peter & James). Credentials/bios publish ONLY with verification evidence."""

    name = models.CharField(max_length=120)
    display_name = models.CharField(max_length=120, blank=True, default='')
    slug = models.SlugField(max_length=120, unique=True)
    role_title = models.CharField(max_length=140, default='Lake Naivasha Boat Captain')
    bio = models.TextField(blank=True, default='')
    languages = models.CharField(max_length=120, blank=True, default='English, Swahili')
    route_specialties = models.CharField(max_length=240, blank=True, default='')
    years_on_lake = models.PositiveSmallIntegerField(null=True, blank=True)
    credential_summary = models.CharField(max_length=200, blank=True, default='', help_text='Leave blank unless verified')
    photo_key = models.CharField(max_length=60, blank=True, default='')
    photo_consent_recorded = models.BooleanField(default=False)
    verification_evidence = models.TextField(blank=True, default='')
    verified_at = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    experiences = models.ManyToManyField('catalogue.Experience', blank=True, related_name='captains')

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.public_name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('editorial:captain_detail', kwargs={'slug': self.slug})

    @property
    def public_name(self) -> str:
        return self.display_name or self.name

    @property
    def is_publicly_verified(self) -> bool:
        return bool(self.is_active and self.verified_at and self.verification_evidence)


class EditorialArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_active=True, status='PUBLISHED')


class EditorialArticle(models.Model):
    objects = EditorialArticleQuerySet.as_manager()

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('IN_REVIEW', 'In Review'),
        ('FACT_CHECKED', 'Fact-Checked'),
        ('PUBLISHED', 'Published'),
        ('ARCHIVED', 'Archived'),
    ]
    CLUSTER_CHOICES = [
        ('PRICE_PLANNING', 'Price & Planning'),
        ('CRESCENT_ISLAND', 'Crescent Island'),
        ('WILDLIFE', 'Wildlife & Birding'),
        ('TIME_OF_DAY', 'Time of Day & Weather'),
        ('LOGISTICS', 'Travel Logistics & Pickup'),
        ('OCCASIONS', 'Private, Family & Group Planning'),
        ('LOCAL_EXPERTISE', 'Captain Insights & Safety'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    cluster = models.CharField(max_length=24, choices=CLUSTER_CHOICES, default='PRICE_PLANNING')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    direct_answer = models.TextField(help_text='Concise answer-first opening (40–90 words)')
    excerpt = models.CharField(max_length=280)
    body = models.TextField()
    hero_photo_key = models.CharField(max_length=60, default='shoreline')

    byline_label = models.CharField(max_length=120, default='Sunfish Boat Rides Naivasha Editorial Team')
    author_captain = models.ForeignKey(Captain, null=True, blank=True, on_delete=models.SET_NULL, related_name='authored_articles')
    captain_review_consent = models.BooleanField(
        default=False,
        help_text='Required before displaying a named captain as author or reviewer.',
    )
    editor_name = models.CharField(max_length=120, default='Sunfish Operations')
    related_experience = models.ForeignKey(
        'catalogue.Experience', null=True, blank=True, on_delete=models.SET_NULL, related_name='journal_articles'
    )

    seo_title = models.CharField(max_length=70, blank=True, default='')
    meta_description = models.CharField(max_length=160, blank=True, default='')
    published_at = models.DateField(default=timezone.localdate)
    last_reviewed_at = models.DateField(default=timezone.localdate)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-published_at', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('editorial:journal_detail', kwargs={'slug': self.slug})

    @property
    def public_byline(self) -> str:
        if self.captain_review_consent and self.author_captain_id and self.author_captain.is_publicly_verified:
            return self.author_captain.public_name
        return self.byline_label

    @property
    def reading_minutes(self) -> int:
        words = len(strip_tags(self.body).split())
        return max(1, (words + 200) // 210)


class ArticleSource(models.Model):
    article = models.ForeignKey(EditorialArticle, on_delete=models.CASCADE, related_name='sources')
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(blank=True, default='')
    claim_supported = models.CharField(max_length=255)
    verified_at = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['pk']


class FAQ(models.Model):
    CATEGORY_CHOICES = [
        ('PRICES', 'Pricing & Fees'),
        ('BOOKING', 'Booking & Availability'),
        ('CRESCENT_ISLAND', 'Crescent Island'),
        ('SAFETY_WEATHER', 'Safety & Weather'),
        ('LOGISTICS', 'Meeting Point & Pickup'),
        ('AGENCY_B2B', 'Travel Agencies & Groups'),
    ]

    question = models.CharField(max_length=240)
    answer = models.TextField()
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES, default='BOOKING')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    last_reviewed_at = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['order', 'pk']


class ReviewSnapshot(models.Model):
    """Real attributable guest reviews only — inactive by default; never fabricate stars or counts."""
    source = models.CharField(max_length=60, default='Google Business Profile')
    guest_name = models.CharField(max_length=120, blank=True, default='')
    quote_text = models.TextField(blank=True, default='')
    source_url = models.URLField(blank=True, default='')
    verification_evidence = models.TextField(blank=True, default='')
    verified_at = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ['-verified_at']
