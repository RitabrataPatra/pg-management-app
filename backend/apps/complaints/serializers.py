from rest_framework import serializers

from apps.tenants.models import Tenancy
from apps.organizations.models import Membership
from .models import Complaint


class ComplaintSerializer(serializers.ModelSerializer):

    tenant_name = serializers.CharField(
        source="tenancy.tenant.full_name",
        read_only=True,
    )

    room_number = serializers.CharField(
        source="tenancy.room.room_number",
        read_only=True,
    )

    class Meta:
        model = Complaint
        fields = [
            "id",
            "tenancy",
            "tenant_name",
            "room_number",
            "title",
            "description",
            "category",
            "status",
            "resolution_note",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "resolution_note",
            "created_at",
            "updated_at",
        ]

    def validate_tenancy(self, tenancy):
        user = self.context["request"].user

        has_permission = Membership.objects.filter(
            user=user,
            organization=tenancy.tenant.organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to access this tenancy."
            )

        return tenancy

class ComplaintStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Complaint
        fields = [
            "status",
            "resolution_note",
        ]

    def validate(self, attrs):
        instance = self.instance
        new_status = attrs.get("status", instance.status)

        allowed_transitions = {
            Complaint.Status.OPEN: [
                Complaint.Status.IN_PROGRESS,
                Complaint.Status.CLOSED,
            ],
            Complaint.Status.IN_PROGRESS: [
                Complaint.Status.RESOLVED,
                Complaint.Status.CLOSED,
            ],
            Complaint.Status.RESOLVED: [
                Complaint.Status.CLOSED,
                Complaint.Status.IN_PROGRESS,
            ],
            Complaint.Status.CLOSED: [],
        }

        if new_status != instance.status:
            if new_status not in allowed_transitions[instance.status]:
                raise serializers.ValidationError(
                    "Invalid complaint status transition."
                )

        if (
            new_status == Complaint.Status.RESOLVED
            and not attrs.get("resolution_note", instance.resolution_note).strip()
        ):
            raise serializers.ValidationError(
                "A resolution note is required when resolving a complaint."
            )

        return attrs

class TenantComplaintSerializer(serializers.ModelSerializer):
    room_number = serializers.CharField(
        source="tenancy.room.room_number",
        read_only=True
    )

    class Meta:
        model = Complaint
        fields = [
            "id",
            "title",
            "description",
            "category",
            "status",
            "resolution_note",
            "room_number",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "resolution_note",
            "room_number",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        from apps.tenants.models import Tenancy

        user = self.context["request"].user

        tenancy = Tenancy.objects.filter(
            tenant__user=user,
            status=Tenancy.Status.ACTIVE,
        ).first()

        if not tenancy:
            raise serializers.ValidationError(
                "You need an active room allocation to raise a complaint."
            )

        return Complaint.objects.create(
            tenancy=tenancy,
            **validated_data
        )

