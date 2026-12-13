from django.db import models


class Property(models.Model):

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="properties"
    )

    name = models.CharField(max_length=255)

    address = models.TextField()

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    pincode = models.CharField(max_length=10)

    contact_number = models.CharField(max_length=15, blank=True)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.city}"


class Room(models.Model):
    class RoomType(models.TextChoices):
        SINGLE = "SINGLE", "Single Sharing"
        DOUBLE = "DOUBLE", "Double Sharing"
        TRIPLE = "TRIPLE", "Triple Sharing"
        FOUR = "FOUR", "Four Sharing"

    property = models.ForeignKey(
        Property,
        on_delete=models.PROTECT,
        related_name="rooms"
    )

    room_number = models.CharField(max_length=20)
    floor = models.CharField(max_length=20, blank=True)

    room_type = models.CharField(
        max_length=20,
        choices=RoomType.choices
    )

    sharing_capacity = models.PositiveSmallIntegerField()
    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["property", "room_number"],
                name="unique_room_number_per_property"
            ),
            models.CheckConstraint(
                condition=models.Q(sharing_capacity__gte=1),
                name="room_capacity_at_least_one"
            ),
            models.CheckConstraint(
                condition=models.Q(monthly_rent__gte=0),
                name="room_rent_non_negative"
            ),
        ]

    def __str__(self):
        return f"{self.property.name} - Room {self.room_number}"