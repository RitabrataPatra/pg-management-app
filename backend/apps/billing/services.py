from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.db.models import Q

from .models import Invoice, InvoiceItem
from apps.tenants.models import Tenancy


def money(value):
    return Decimal(value).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


@transaction.atomic
def create_invoice(
    tenancy,
    billing_month,
    due_date,
    additional_items=None,
    discount_amount=Decimal("0.00"),
):
    tenancy = Tenancy.objects.select_for_update().get(
        pk=tenancy.pk
    )

    if tenancy.status != Tenancy.Status.ACTIVE:
        raise ValueError("Cannot generate an invoice for an inactive tenancy.")

    if billing_month.day != 1:
        raise ValueError("Billing month must be the first day of a month.")

    if due_date < billing_month:
        raise ValueError("Due date cannot be before the billing month.")

    discount_amount = money(discount_amount)

    if discount_amount < 0:
        raise ValueError("Discount cannot be negative.")

    additional_items = additional_items or []

    invoice = Invoice.objects.create(
        tenancy=tenancy,
        billing_month=billing_month,
        due_date=due_date,
        status=Invoice.Status.DRAFT,
    )

    # Add monthly rent.
    InvoiceItem.objects.create(
        invoice=invoice,
        description="Monthly Rent",
        quantity=Decimal("1"),
        unit_price=tenancy.monthly_rent,
        amount=money(tenancy.monthly_rent),
    )

    # Add additional charges.
    for item in additional_items:

        description = item["description"]
        quantity = Decimal(str(item.get("quantity", 1)))
        unit_price = money(item["unit_price"])

        if not description.strip():
            raise ValueError("Invoice item description cannot be empty.")

        if quantity <= 0:
            raise ValueError("Invoice item quantity must be positive.")

        if unit_price < 0:
            raise ValueError("Invoice item price cannot be negative.")

        amount = money(quantity * unit_price)

        InvoiceItem.objects.create(
            invoice=invoice,
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            amount=amount,
        )

    subtotal = sum(
        (item.amount for item in invoice.items.all()),
        Decimal("0.00"),
    )

    if discount_amount > subtotal:
        raise ValueError("Discount cannot exceed invoice subtotal.")

    invoice.subtotal = money(subtotal)
    invoice.discount_amount = discount_amount
    invoice.total_amount = money(subtotal - discount_amount)

    invoice.save(update_fields=[
        "subtotal",
        "discount_amount",
        "total_amount",
        "updated_at",
    ])

    return invoice