from django.urls import path

from .views import TenantInvoiceListView, TenantPaymentCreateView, TenantPaymentHistoryView

from .views import InvoiceDetailView, InvoiceGenerationView, InvoiceIssueView , InvoiceListView, InvoicePDFView, PaymentCreateView, PaymentHistoryView, PaymentReceiptView


urlpatterns = [
    path(
        "generate/",
        InvoiceGenerationView.as_view(),
        name="invoice-generate",
    ),

    path(
        "",
        InvoiceListView.as_view(),
        name="invoice-list",
    ),
    path(
        "<int:pk>/download/",
        InvoicePDFView.as_view(),
        name="invoice-download",
    ),

    
    path(
        "<int:pk>/",
        InvoiceDetailView.as_view(),
        name="invoice-detail",
    ),
    path(
        "<int:pk>/issue/",
        InvoiceIssueView.as_view(),
        name="invoice-issue",
    ),
    path(
        "payments/",
        PaymentCreateView.as_view(),
        name="payment-create",
    ),

    path(
    "payments/history/",
    PaymentHistoryView.as_view(),
    name="payment-history",
    ),

    path(
    "payments/<int:pk>/receipt/",
    PaymentReceiptView.as_view(),
    name="payment-receipt",
    ),
    path(
    "my-invoices/",
    TenantInvoiceListView.as_view(),
    name="tenant-invoice-list"
    ),
    path(
    "my-payments/",
    TenantPaymentHistoryView.as_view(),
    name="tenant-payment-history"
    ),
    path(
    "my-payments/create/",
    TenantPaymentCreateView.as_view(),
    name="tenant-payment-create",
),
    
]