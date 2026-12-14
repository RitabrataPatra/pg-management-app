from django.test import TestCase

# Create your tests here.
from datetime import date
from decimal import Decimal


from apps.organizations.models import Organization
from apps.properties.models import Property, Room
from apps.tenants.models import Tenant, Tenancy

from .models import Invoice
from .services import create_invoice


class InvoiceServiceTests(TestCase):

    def setUp(self):

        self.organization = Organization.objects.create(
            name="Test PG"
        )

        self.property = Property.objects.create(
            organization=self.organization,
            name="Sunrise PG",
            address="Test Address",
            city="Kolkata",
            state="West Bengal",
            pincode="700001",
        )

        self.room = Room.objects.create(
            property=self.property,
            room_number="101",
            room_type="TRIPLE",
            sharing_capacity=3,
            monthly_rent=Decimal("7000.00"),
        )

        self.tenant = Tenant.objects.create(
            organization=self.organization,
            full_name="Rahul Sharma",
            phone="9876543210",
        )

        self.tenancy = Tenancy.objects.create(
            tenant=self.tenant,
            room=self.room,
            start_date=date(2026, 1, 1),
            monthly_rent=Decimal("7000.00"),
            security_deposit=Decimal("5000.00"),
        )

    def test_invoice_calculation(self):

        invoice = create_invoice(
            tenancy=self.tenancy,
            billing_month=date(2026, 12, 1),
            due_date=date(2027, 1, 5),
            additional_items=[
                {
                    "description": "Electricity",
                    "quantity": 1,
                    "unit_price": "500.00",
                },
                {
                    "description": "Maintenance",
                    "quantity": 1,
                    "unit_price": "300.00",
                },
            ],
            discount_amount=Decimal("300.00"),
        )

        self.assertEqual(
            invoice.subtotal,
            Decimal("7800.00"),
        )

        self.assertEqual(
            invoice.discount_amount,
            Decimal("300.00"),
        )

        self.assertEqual(
            invoice.total_amount,
            Decimal("7500.00"),
        )

        self.assertEqual(invoice.items.count(), 3)

    def test_duplicate_invoice_prevention(self):

        create_invoice(
            tenancy=self.tenancy,
            billing_month=date(2026, 12, 1),
            due_date=date(2027, 1, 5),
        )

        with self.assertRaises(Exception):
            create_invoice(
                tenancy=self.tenancy,
                billing_month=date(2026, 12, 1),
                due_date=date(2027, 1, 5),
            )

        self.assertEqual(
            Invoice.objects.filter(
                tenancy=self.tenancy,
                billing_month=date(2026, 12, 1),
            ).count(),
            1,
        )

    def test_discount_cannot_exceed_subtotal(self):

        with self.assertRaises(ValueError):
            create_invoice(
                tenancy=self.tenancy,
                billing_month=date(2026, 12, 1),
                due_date=date(2027, 1, 5),
                discount_amount=Decimal("8000.00"),
            )

        self.assertEqual(Invoice.objects.count(), 0)