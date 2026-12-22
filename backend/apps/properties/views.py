from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.organizations.models import Membership
from .models import Property, Room
from .serializers import PropertySerializer, RoomSerializer
from django.db.models import Count, Q, F, IntegerField, ExpressionWrapper

class PropertyListCreateView(generics.ListCreateAPIView):

    serializer_class = PropertySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Property.objects.filter(
            organization__memberships__user=self.request.user,
            organization__memberships__is_active=True
        ).select_related("organization").distinct()

    def perform_create(self, serializer):
        memberships = Membership.objects.filter(
            user=self.request.user,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).select_related("organization")

        if memberships.count() != 1:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                "You must have exactly one active owner or manager organization to create a property."
            )

        serializer.save(organization=memberships.first().organization)

class RoomListCreateView(generics.ListCreateAPIView):
    serializer_class = RoomSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        active_tenancies = Count(
            "tenancies",
            filter=Q(tenancies__status="ACTIVE"),
        )
        return Room.objects.filter(
            property__organization__memberships__user=self.request.user,
            property__organization__memberships__is_active=True,
        ).annotate(
            occupied_count=active_tenancies,
            vacancy_count=ExpressionWrapper(
                F("sharing_capacity") - active_tenancies,
                output_field=IntegerField(),
            ),
        ).select_related(
            "property",
            "property__organization",
        ).distinct()