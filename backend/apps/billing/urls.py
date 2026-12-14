from django.urls import path

from .views import InvoiceDetailView, InvoiceGenerationView, InvoiceIssueView , InvoiceListView, InvoicePDFView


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
    
]