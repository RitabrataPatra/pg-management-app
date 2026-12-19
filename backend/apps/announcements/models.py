from django.db import models

# Create your models here.

from apps.organizations.models import Organization, Membership


class Announcement(models.Model):

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="announcements",
    )

    created_by = models.ForeignKey(
        Membership,
        on_delete=models.PROTECT,
        related_name="announcements",
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    is_published = models.BooleanField(default=False)

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title