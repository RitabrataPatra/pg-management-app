from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.announcements.models import Announcement

from .serializers import TenantDashboardSerializer


from apps.organizations.models import Membership
from apps.properties.models import Property, Room
from apps.tenants.models import Tenant, Tenancy

from .serializers import OwnerDashboardSerializer

from django.db.models import Sum, Q, F, Value, DecimalField
from django.db.models.functions import Coalesce
from django.utils import timezone

from apps.complaints.models import Complaint
from apps.billing.models import Invoice, Payment


class OwnerDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        membership = Membership.objects.filter(
            user=request.user,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).first()

        if not membership:
            return Response(
                {"detail": "You don't have permission to access this dashboard."},
                status=403,
            )

        organization = membership.organization

        total_properties = Property.objects.filter(
            organization=organization,
            is_active=True,
        ).count()

        rooms = Room.objects.filter(
            property__organization=organization,
            property__is_active=True,
            is_active=True,
        )

        total_rooms = rooms.count()

        total_beds = sum(
            rooms.values_list("sharing_capacity", flat=True)
        )

        occupied_beds = Tenancy.objects.filter(
            tenant__organization=organization,
            status=Tenancy.Status.ACTIVE,
            room__is_active=True,
            room__property__is_active=True,
        ).count()

        vacant_beds = max(total_beds - occupied_beds, 0)

        active_tenants = Tenant.objects.filter(
            organization=organization,
            is_active=True,
        ).count()

        pending_complaints = Complaint.objects.filter(
            tenancy__tenant__organization=organization,
            status__in=[
                Complaint.Status.OPEN,
                Complaint.Status.IN_PROGRESS,
            ],
        ).count()

        issued_invoices = Invoice.objects.filter(
            tenancy__tenant__organization=organization,
            status=Invoice.Status.ISSUED,
        ).annotate(
            total_paid=Coalesce(
                Sum(
                    "payments__amount",
                    filter=Q(
                        payments__status=Payment.Status.SUCCESS
                    ),
                ),
                Value(0),
                output_field=DecimalField(
                    max_digits=12,
                    decimal_places=2,
                ),
            )
        )

        unpaid_invoices = issued_invoices.filter(
            total_amount__gt=F("total_paid")
        ).count()

        overdue_invoices = issued_invoices.filter(
            due_date__lt=timezone.localdate(),
            total_amount__gt=F("total_paid"),
        ).count()

        total_issued_invoices = issued_invoices.count()

        total_revenue_collected = Payment.objects.filter(
            invoice__tenancy__tenant__organization=organization,
            status=Payment.Status.SUCCESS,
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        data = {
            "total_properties": total_properties,
            "total_rooms": total_rooms,
            "total_beds": total_beds,
            "occupied_beds": occupied_beds,
            "vacant_beds": vacant_beds,
            "active_tenants": active_tenants,
            "pending_complaints": pending_complaints,
            "total_issued_invoices": total_issued_invoices,
            "unpaid_invoices": unpaid_invoices,
            "overdue_invoices": overdue_invoices,
            "total_revenue_collected": total_revenue_collected,
        }

        serializer = OwnerDashboardSerializer(data)

        return Response(serializer.data)



class TenantDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        try:
            tenant = Tenant.objects.select_related(
                "organization"
            ).get(user=request.user)
        except Tenant.DoesNotExist:
            return Response(
                {"detail": "No tenant profile is linked to this account."},
                status=404,
            )

        tenancy = Tenancy.objects.filter(
            tenant=tenant,
            status=Tenancy.Status.ACTIVE,
        ).select_related(
            "room",
            "tenant__organization",
        ).first()

        if not tenancy:
            return Response(
                {"detail": "You don't have an active tenancy."},
                status=404,
            )

        invoices = Invoice.objects.filter(
            tenancy=tenancy,
            status=Invoice.Status.ISSUED,
        ).prefetch_related("payments")

        outstanding_balance = 0
        next_due_date = None

        for invoice in invoices:
            paid = sum(
                (
                    payment.amount
                    for payment in invoice.payments.all()
                    if payment.status == Payment.Status.SUCCESS
                ),
                0,
            )

            balance = max(invoice.total_amount - paid, 0)
            outstanding_balance += balance

            if balance > 0:
                if next_due_date is None or invoice.due_date < next_due_date:
                    next_due_date = invoice.due_date

        recent_payments = list(
            Payment.objects.filter(
                invoice__tenancy=tenancy,
                status=Payment.Status.SUCCESS,
            ).order_by("-paid_at")[:5].values(
                "amount",
                "payment_method",
                "paid_at",
                "invoice__invoice_number",
            )
        )

        open_complaints = Complaint.objects.filter(
            tenancy=tenancy,
            status__in=[
                Complaint.Status.OPEN,
                Complaint.Status.IN_PROGRESS,
            ],
        ).count()

        latest_announcements = list(
            Announcement.objects.filter(
                organization=tenant.organization,
                is_published=True,
            ).order_by("-published_at")[:5].values(
                "title",
                "message",
                "published_at",
            )
        )

        data = {
            "tenant_name": tenant.full_name,
            "organization_name": tenant.organization.name,
            "room_number": tenancy.room.room_number,
            "room_type": tenancy.room.room_type,
            "monthly_rent": tenancy.monthly_rent,
            "outstanding_balance": outstanding_balance,
            "next_due_date": next_due_date,
            "recent_payments": recent_payments,
            "open_complaints": open_complaints,
            "latest_announcements": latest_announcements,
        }

        serializer = TenantDashboardSerializer(data)

        return Response(serializer.data)