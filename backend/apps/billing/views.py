from django.shortcuts import render

# Create your views here.
from .models import Payment
from .serializers import PaymentHistorySerializer
from .serializers import PaymentCreateSerializer
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import UpdateAPIView, ValidationError
from django.http import FileResponse
from rest_framework.views import APIView
from rest_framework.exceptions import NotFound

from apps.organizations.models import Membership
from .pdf import generate_invoice_pdf
from .pdf import generate_payment_receipt_pdf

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


class PaymentReceiptView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        payment = Payment.objects.filter(
            pk=pk,
            invoice__tenancy__tenant__organization__memberships__user=request.user,
            invoice__tenancy__tenant__organization__memberships__is_active=True,
            invoice__tenancy__tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).distinct().first()

        if payment is None:
            raise NotFound("Payment not found.")

        if payment.status != Payment.Status.SUCCESS:
            raise ValidationError(
                "A receipt is available only for successful payments."
            )

        pdf_buffer = generate_payment_receipt_pdf(payment)

        return FileResponse(
            pdf_buffer,
            as_attachment=True,
            filename=f"receipt-{payment.transaction_id}.pdf",
            content_type="application/pdf",
        )

class PaymentCreateView(generics.CreateAPIView):
    serializer_class = PaymentCreateSerializer
    permission_classes = [IsAuthenticated]

class PaymentHistoryView(generics.ListAPIView):
    serializer_class = PaymentHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(
            invoice__tenancy__tenant__organization__memberships__user=self.request.user,
            invoice__tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "invoice",
            "invoice__tenancy",
            "invoice__tenancy__tenant",
        ).distinct().order_by("-created_at")