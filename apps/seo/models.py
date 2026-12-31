"""Controlled Sunfish-only URL redirect rules (never mutates or redirects Nova/Vela)."""
from django.core.exceptions import ValidationError
from django.db import models


class Redirect(models.Model):
    old_path = models.CharField(max_length=255, unique=True)
    new_path = models.CharField(max_length=255)
    status_code = models.PositiveSmallIntegerField(default=301, choices=[(301, '301 Permanent'), (302, '302 Temporary')])
    rationale = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['old_path']

    def clean(self):
        super().clean()
        if not self.old_path.startswith('/') or not self.new_path.startswith('/') or self.new_path.startswith('//'):
            raise ValidationError('Redirect paths must be safe internal relative paths starting with "/".')
        if self.old_path == self.new_path:
            raise ValidationError('old_path and new_path cannot be identical.')
