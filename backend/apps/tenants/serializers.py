from rest_framework import serializers

from .models import Tenant , Tenancy
from apps.organizations.models import Organization, Membership
from apps.properties.models import Room

from django.db import transaction
from django.utils import timezone

class TenantSerializer(serializers.ModelSerializer):

    organization = serializers.PrimaryKeyRelatedField(
        queryset=Organization.objects.all()
    )

    class Meta:
        model = Tenant
        fields = [
            "id",
            "organization",
            "full_name",
            "phone",
            "email",
            "emergency_contact_name",
            "emergency_contact_phone",
            "address",
            "notes",
            "is_active",
            "created_at",
            "updated_at",
        ]
        ## fields that are read-only and cannot be modified by the user/client
        read_only_fields = [
            "id",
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
            ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to manage this organization."
            )

        return organization

class TenancyAllocationSerializer(serializers.ModelSerializer):
    

    tenant = serializers.PrimaryKeyRelatedField(
        queryset=Tenant.objects.all()
    )

    room = serializers.PrimaryKeyRelatedField(
        queryset=Room.objects.all()
    )

    class Meta:
        model = Tenancy
        fields = [
            "id",
            "tenant",
            "room",
            "start_date",
            "end_date",
            "monthly_rent",
            "security_deposit",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "status",
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "monthly_rent": {"required": False},
            "security_deposit": {"required": False},
        }

    def validate(self, attrs):

        tenant = attrs["tenant"]
        room = attrs["room"]

        if tenant.organization_id != room.property.organization_id:
            raise serializers.ValidationError(
                "Tenant and room must belong to the same organization."
            )

        user = self.context["request"].user

        has_permission = Membership.objects.filter(
        user=user,
        organization=tenant.organization,
        is_active=True,
        role__in=[
        Membership.Role.OWNER,
        Membership.Role.MANAGER,
        ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
            "You don't have permission to allocate tenants in this organization."
        )

        if not tenant.is_active:
            raise serializers.ValidationError(
                "Cannot allocate an inactive tenant."
            )

        if not room.is_active:
            raise serializers.ValidationError(
                "Cannot allocate a tenant to an inactive room."
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        tenant = Tenant.objects.select_for_update().get(
            pk=validated_data["tenant"].pk
        )

        room = Room.objects.select_for_update().get(
            pk=validated_data["room"].pk
        )

        # Check whether tenant already has an active tenancy.
        has_active_tenancy = Tenancy.objects.filter(
            tenant=tenant,
            status=Tenancy.Status.ACTIVE,
        ).exists()

        if has_active_tenancy:
            raise serializers.ValidationError(
                "This tenant already has an active tenancy."
            )

        # Check room capacity.
        occupied_count = Tenancy.objects.filter(
            room=room,
            status=Tenancy.Status.ACTIVE,
        ).count()

        if occupied_count >= room.sharing_capacity:
            raise serializers.ValidationError(
                "This room is already full."
            )

        # Use room's default rent if no custom rent was provided.
        validated_data["monthly_rent"] = validated_data.get(
            "monthly_rent",
            room.monthly_rent,
        )

        validated_data["tenant"] = tenant
        validated_data["room"] = room
        return Tenancy.objects.create(
            **validated_data
        )

class TenancyCheckoutSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tenancy
        fields = ["end_date"]

    def validate(self, attrs):

        tenancy = self.instance

        if tenancy.status != Tenancy.Status.ACTIVE:
            raise serializers.ValidationError(
                "This tenancy has already ended."
            )

        end_date = attrs.get("end_date", timezone.localdate())

        if end_date < tenancy.start_date:
            raise serializers.ValidationError(
                "End date cannot be earlier than start date."
            )

        attrs["end_date"] = end_date

        return attrs

    def update(self, instance, validated_data):

        instance.end_date = validated_data["end_date"]
        instance.status = Tenancy.Status.ENDED

        instance.save(update_fields=[
            "end_date",
            "status",
            "updated_at",
        ])

        return instance





class PublicOrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["id", "name"]
        read_only_fields = fields


from .models import JoiningRequest


class JoiningRequestSerializer(serializers.ModelSerializer):

    class Meta:
        model = JoiningRequest
        fields = [
            "id",
            "organization",
            "message",
            "status",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "created_at",
        ]

    def validate_organization(self, organization):
        if not organization.is_active:
            raise serializers.ValidationError(
                "This PG organization is currently inactive."
            )

        user = self.context["request"].user

        # A user who is already linked to a tenant profile
        # cannot submit another joining request.
        from apps.tenants.models import Tenant

        if Tenant.objects.filter(user=user).exists():
            raise serializers.ValidationError(
                "Your account is already linked to a tenant profile."
            )

        return organization

    def create(self, validated_data):
        return JoiningRequest.objects.create(
            user=self.context["request"].user,
            **validated_data
        )

class OwnerJoiningRequestSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True
    )

    class Meta:
        model = JoiningRequest
        fields = [
            "id",
            "user_email",
            "organization",
            "organization_name",
            "message",
            "status",
            "created_at",
        ]
        read_only_fields = fields

class JoiningRequestReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = JoiningRequest
        fields = ["status"]

    def validate_status(self, value):
        if value not in [
            JoiningRequest.Status.APPROVED,
            JoiningRequest.Status.REJECTED,
        ]:
            raise serializers.ValidationError(
                "You can only approve or reject a joining request."
            )

        if self.instance.status != JoiningRequest.Status.PENDING:
            raise serializers.ValidationError(
                "This joining request has already been reviewed."
            )

        return value
    
class TenantSelfProfileSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True
    )

    class Meta:
        model = Tenant
        fields = [
            "id",
            "full_name",
            "email",
            "phone",
            # "emergency_contact",
            "address",
            "organization",
            "organization_name",
            "is_active",
            "created_at",
        ]
        read_only_fields = fields

class TenantSelfTenancySerializer(serializers.ModelSerializer):
    room_number = serializers.CharField(
        source="room.room_number",
        read_only=True
    )

    class Meta:
        model = Tenancy
        fields = [
            "id",
            "room",
            "room_number",
            "start_date",
            "end_date",
            "monthly_rent",
            "security_deposit",
            "status",
        ]
        read_only_fields = fields