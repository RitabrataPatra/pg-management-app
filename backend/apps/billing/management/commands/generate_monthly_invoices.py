from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import IntegrityError
from django.utils import timezone

from apps.tenants.models import Tenancy
from apps.billing.services import create_invoice


class Command(BaseCommand):

    help = "Generate monthly invoices for all active tenancies."

    def add_arguments(self, parser):
        parser.add_argument(
            "--month",
            type=str,
            help="Billing month in YYYY-MM format. Defaults to current month.",
        )

        parser.add_argument(
            "--due-date",
            type=str,
            help="Invoice due date in YYYY-MM-DD format.",
        )

    def handle(self, *args, **options):

        # Determine billing month
        if options["month"]:
            try:
                year, month = map(int, options["month"].split("-"))
                billing_month = date(year, month, 1)
            except ValueError:
                self.stdout.write(
                    self.style.ERROR("Invalid month. Use YYYY-MM.")
                )
                return
        else:
            today = timezone.localdate()
            billing_month = today.replace(day=1)

        # Determine due date
        if options["due_date"]:
            try:
                due_date = date.fromisoformat(options["due_date"])
            except ValueError:
                self.stdout.write(
                    self.style.ERROR("Invalid due date. Use YYYY-MM-DD.")
                )
                return
        else:
            if billing_month.month == 12:
                next_month = date(billing_month.year + 1, 1, 1)
            else:
                next_month = date(
                    billing_month.year,
                    billing_month.month + 1,
                    1,
                )

            due_date = next_month.replace(day=5)

        tenancies = Tenancy.objects.filter(
            status=Tenancy.Status.ACTIVE
        ).select_related("tenant")

        created_count = 0
        skipped_count = 0

        for tenancy in tenancies:
            try:
                create_invoice(
                    tenancy=tenancy,
                    billing_month=billing_month,
                    due_date=due_date,
                    additional_items=[],
                    discount_amount=Decimal("0.00"),
                )

                created_count += 1

            except IntegrityError:
                # Invoice already exists for this tenancy and month.
                skipped_count += 1

            except ValueError as error:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped tenancy {tenancy.id}: {error}"
                    )
                )
                skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Invoice generation completed. "
                f"Created: {created_count}, "
                f"Skipped: {skipped_count}"
            )
        )