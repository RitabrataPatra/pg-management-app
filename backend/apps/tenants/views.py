from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied

from .models import JoiningRequest
from .serializers import JoiningRequestReviewSerializer, OwnerJoiningRequestSerializer, TenantSelfTenancySerializer
from .services import review_joining_request

from apps.organizations.models import Membership, Organization

from .models import JoiningRequest, Tenancy, Tenant
from .serializers import PublicOrganizationSerializer, TenancyAllocationSerializer, TenantSerializer , TenancyCheckoutSerializer
from .serializers import OwnerJoiningRequestSerializer
from .serializers import JoiningRequestSerializer
from .serializers import TenantSelfProfileSerializer


from rest_framework.exceptions import NotFound
class TenantListCreateView(generics.ListCreateAPIView):

    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Tenant.objects.filter(
            organization__memberships__user=self.request.user,
            organization__memberships__is_active=True,
        ).select_related(
            "organization",
        ).distinct()

class TenancyAllocationView(generics.CreateAPIView):

    serializer_class = TenancyAllocationSerializer
    permission_classes = [IsAuthenticated]



class TenancyCheckoutView(generics.UpdateAPIView):

    serializer_class = TenancyCheckoutSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):

        return Tenancy.objects.filter(
            tenant__organization__memberships__user=self.request.user,
            tenant__organization__memberships__is_active=True,
            tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).select_for_update()

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)



class PublicOrganizationListView(generics.ListAPIView):
    serializer_class = PublicOrganizationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Organization.objects.filter(is_active=True).order_by("name")



class JoiningRequestCreateView(generics.CreateAPIView):
    serializer_class = JoiningRequestSerializer
    permission_classes = [IsAuthenticated]


class OwnerJoiningRequestListView(generics.ListAPIView):
    serializer_class = OwnerJoiningRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return JoiningRequest.objects.filter(
            organization__memberships__user=self.request.user,
            organization__memberships__is_active=True,
            organization__memberships__role__in=[
                "OWNER",
                "MANAGER",
            ],
        ).select_related(
            "user",
            "organization",
        ).distinct().order_by("-created_at")

class JoiningRequestReviewView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        joining_request = get_object_or_404(
            JoiningRequest,
            id=pk,
        )

        membership = Membership.objects.filter(
            user=request.user,
            organization=joining_request.organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).first()

        if not membership:
            raise PermissionDenied(
                "Only owners and managers of this PG can review requests."
            )

        serializer = JoiningRequestReviewSerializer(
            joining_request,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        reviewed_request = review_joining_request(
            joining_request_id=joining_request.id,
            reviewer_membership=membership,
            status=serializer.validated_data["status"],
        )

        response_serializer = OwnerJoiningRequestSerializer(
            reviewed_request
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )


class TenantSelfProfileView(generics.RetrieveAPIView):
    serializer_class = TenantSelfProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return Tenant.objects.select_related(
                "organization"
            ).get(user=self.request.user)
        except Tenant.DoesNotExist:
            raise NotFound(
                "Your account is not linked to a tenant profile yet."
            )

class TenantSelfTenancyView(generics.ListAPIView):
    serializer_class = TenantSelfTenancySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Tenancy.objects.filter(
            tenant__user=self.request.user,
            status=Tenancy.Status.ACTIVE,
        ).select_related(
            "room",
            "tenant",
        ).order_by("-start_date")