from rest_framework import serializers

from .models import Property, Room
from apps.organizations.models import Organization, Membership


class PropertySerializer(serializers.ModelSerializer):

    # organization = serializers.PrimaryKeyRelatedField(
    #     queryset=Organization.objects.all()
    # )
    organization = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Property
        fields = [
            "id",
            "organization",
            "name",
            "address",
            "city",
            "state",
            "pincode",
            "contact_number",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "organization",
            "is_active",
            "created_at",
            "updated_at",
        ]

    def validate_organization(self, organization):

        user = self.context["request"].user

        has_permission = Membership.objects.filter(
            user=user,
            organization=organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ]
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to manage this organization."
            )

        return organization

    
class RoomSerializer(serializers.ModelSerializer):
    property = serializers.PrimaryKeyRelatedField(
        queryset=Property.objects.all()
    )

    occupied_count = serializers.IntegerField(read_only=True)
    vacancy_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Room
        fields = [
            "id",
            "property",
            "room_number",
            "floor",
            "room_type",
            "sharing_capacity",
            "monthly_rent",
            "description",
            "is_active",
            "created_at",
            "updated_at",
            "occupied_count",
            "vacancy_count",
        ]

        read_only_fields = [
            "id",
            "is_active",
            "created_at",
            "updated_at",
        ]

    def validate_property(self, property):
        user = self.context["request"].user

        has_permission = Membership.objects.filter(
            user=user,
            organization=property.organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to manage this property."
            )

        return property

    def validate(self, attrs):
        room_type = attrs.get(
        "room_type",
        getattr(self.instance, "room_type", None)
    )

        capacity = attrs.get(
        "sharing_capacity",
        getattr(self.instance, "sharing_capacity", None)
        )

        expected_capacity = {
        "SINGLE": 1,
        "DOUBLE": 2,
        "TRIPLE": 3,
        "FOUR": 4,
        }

        if room_type and capacity != expected_capacity[room_type]:
            raise serializers.ValidationError({
            "sharing_capacity": "Capacity must match the selected room type."
        })

        return attrs