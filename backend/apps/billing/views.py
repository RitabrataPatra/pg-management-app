from django.shortcuts import render

# Create your views here.

from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import UpdateAPIView
from django.http import FileResponse
from rest_framework.views import APIView
from rest_framework.exceptions import NotFound

from apps.organizations.models import Membership
from .pdf import generate_invoice_pdf

from .models import Invoice
from .serializers import InvoiceGenerationSerializer , InvoiceDetailSerializer , InvoiceIssueSerializer


class InvoiceGenerationView(generics.CreateAPIView):

    serializer_class = InvoiceGenerationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "tenancy",
            "tenancy__tenant",
            "tenancy__room",
        ).prefetch_related(
            "items",
        ).distinct()


class InvoiceListView(generics.ListAPIView):

    serializer_class = InvoiceDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Invoice.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "tenancy",
            "tenancy__tenant",
            "tenancy__room",
        ).prefetch_related(
            "items",
        ).distinct()


class InvoiceDetailView(generics.RetrieveAPIView):

    serializer_class = InvoiceDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Invoice.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "tenancy",
            "tenancy__tenant",
            "tenancy__room",
        ).prefetch_related(
            "items",
        ).distinct()


class InvoiceIssueView(UpdateAPIView):
    serializer_class = InvoiceIssueSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):
        return Invoice.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
            tenancy__tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).distinct()


class InvoicePDFView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        invoice = Invoice.objects.filter(
            pk=pk,
            tenancy__tenant__organization__memberships__user=request.user,
            tenancy__tenant__organization__memberships__is_active=True,
            tenancy__tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).distinct().first()

        if invoice is None:
            raise NotFound("Invoice not found.")

        if invoice.status != Invoice.Status.ISSUED:
            raise serializers.ValidationError(
                "Only issued invoices can be downloaded."
            )

        pdf_buffer = generate_invoice_pdf(invoice)

        return FileResponse(
            pdf_buffer,
            as_attachment=True,
            filename=f"{invoice.invoice_number}.pdf",
            content_type="application/pdf",
        )
