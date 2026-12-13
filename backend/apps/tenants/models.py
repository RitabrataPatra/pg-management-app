from django.db import models

# Create your models here.


class Tenant(models.Model):

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="tenants",
    )

    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)

    emergency_contact_name = models.CharField(
        max_length=255,
        blank=True,
    )

    emergency_contact_phone = models.CharField(
        max_length=15,
        blank=True,
    )

    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


    

class Tenancy(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ENDED = "ENDED", "Ended"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
        related_name="tenancies",
    )

    room = models.ForeignKey(
        "properties.Room",
        on_delete=models.PROTECT,
        related_name="tenancies",
    )

    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    security_deposit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant"],
                condition=models.Q(status="ACTIVE"),
                name="unique_active_tenancy_per_tenant",
            ),
            models.CheckConstraint(
                condition=models.Q(monthly_rent__gte=0),
                name="tenancy_rent_non_negative",
            ),
            models.CheckConstraint(
                condition=models.Q(security_deposit__gte=0),
                name="tenancy_deposit_non_negative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(end_date__isnull=True)
                    | models.Q(end_date__gte=models.F("start_date"))
                ),
                name="tenancy_end_date_valid",
            ),
        ]

    def __str__(self):
        return f"{self.tenant.full_name} - Room {self.room.room_number}"