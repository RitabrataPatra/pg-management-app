
from django.conf import settings
from django.db import models

from apps.organizations.models import Organization


class Notification(models.Model):

    class Type(models.TextChoices):
        INVOICE = "INVOICE", "Invoice"
        PAYMENT = "PAYMENT", "Payment"
        COMPLAINT = "COMPLAINT", "Complaint"
        ANNOUNCEMENT = "ANNOUNCEMENT", "Announcement"
        GENERAL = "GENERAL", "General",
        JOINING_REQUEST = "JOINING_REQUEST", "Joining Request"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    notification_type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.GENERAL,
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} - {self.recipient}"
# Create your models here.
