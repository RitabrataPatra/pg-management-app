from decimal import Decimal
from django.db import transaction
from django.utils import timezone

from .models import Invoice, Payment


@transaction.atomic
def create_payment(invoice, amount, payment_method):

    # Lock the invoice to prevent concurrent overpayments.
    invoice = Invoice.objects.select_for_update().get(
        pk=invoice.pk
    )

    if invoice.status != Invoice.Status.ISSUED:
        raise ValueError("Payments are only allowed for issued invoices.")

    amount = Decimal(str(amount)).quantize(Decimal("0.01"))

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    # Calculate successful payments only.
    total_paid = sum(
        invoice.payments.filter(
            status=Payment.Status.SUCCESS
        ).values_list("amount", flat=True),
        Decimal("0.00"),
    )

    outstanding = invoice.total_amount - total_paid

    if outstanding <= 0:
        raise ValueError("This invoice is already fully paid.")

    if amount > outstanding:
        raise ValueError(
            f"Payment exceeds outstanding balance of {outstanding}."
        )

    payment = Payment.objects.create(
        invoice=invoice,
        amount=amount,
        payment_method=payment_method,
        status=Payment.Status.SUCCESS,
        paid_at=timezone.now(),
    )

    return payment