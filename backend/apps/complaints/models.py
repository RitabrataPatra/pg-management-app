from django.db import models

# Create your models here.
from django.db import models


class Complaint(models.Model):

    class Category(models.TextChoices):
        PLUMBING = "PLUMBING", "Plumbing"
        ELECTRICAL = "ELECTRICAL", "Electrical"
        CLEANING = "CLEANING", "Cleaning"
        WATER = "WATER", "Water"
        WIFI = "WIFI", "Wi-Fi"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    tenancy = models.ForeignKey(
        "tenants.Tenancy",
        on_delete=models.PROTECT,
        related_name="complaints",
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
    )

    resolution_note = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.status}"