from rest_framework import serializers

from apps.organizations.models import Organization, Membership
from .models import Announcement


class AnnouncementSerializer(serializers.ModelSerializer):

    organization = serializers.PrimaryKeyRelatedField(
        queryset=Organization.objects.all()
    )

    class Meta:
        model = Announcement
        fields = [
            "id",
            "organization",
            "created_by",
            "title",
            "message",
            "is_published",
            "published_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "is_published",
            "published_at",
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
                "You don't have permission to create announcements for this organisation."
            )

        return organization

    def create(self, validated_data):
        user = self.context["request"].user

        membership = Membership.objects.get(
            user=user,
            organization=validated_data["organization"],
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        )

        return Announcement.objects.create(
            created_by=membership,
            **validated_data,
        )

class AnnouncementPublishSerializer(serializers.ModelSerializer):

    class Meta:
        model = Announcement
        fields = [
            "id",
            "title",
            "message",
            "is_published",
            "published_at",
        ]
        read_only_fields = [
            "id",
            "title",
            "message",
            "published_at",
        ]

    def update(self, instance, validated_data):
        if instance.is_published:
            raise serializers.ValidationError(
                "This announcement is already published."
            )

        from django.utils import timezone

        instance.is_published = True
        instance.published_at = timezone.now()

        instance.save(
            update_fields=[
                "is_published",
                "published_at",
                "updated_at",
            ]
        )

        return instance

class TenantAnnouncementSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True
    )

    class Meta:
        model = Announcement
        fields = [
            "id",
            "organization",
            "organization_name",
            "title",
            "message",
            "published_at",
        ]
        read_only_fields = fields