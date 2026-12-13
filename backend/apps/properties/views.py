from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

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