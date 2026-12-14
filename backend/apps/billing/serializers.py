from decimal import Decimal
from django.db import IntegrityError

from rest_framework import serializers

from apps.tenants.models import Tenancy
from apps.organizations.models import Membership

from .models import Invoice , InvoiceItem
from .services import create_invoice


class AdditionalInvoiceItemSerializer(serializers.Serializer):

    description = serializers.CharField(max_length=255)

    quantity = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("1"),
    )

    unit_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )


class InvoiceGenerationSerializer(serializers.Serializer):

    tenancy = serializers.PrimaryKeyRelatedField(
        queryset=Tenancy.objects.all()
    )

    billing_month = serializers.DateField()

    due_date = serializers.DateField()

    discount_amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    additional_items = AdditionalInvoiceItemSerializer(
        many=True,
        required=False,
    )

    def validate(self, attrs):

        tenancy = attrs["tenancy"]
        user = self.context["request"].user

        has_permission = Membership.objects.filter(
            user=user,
            organization=tenancy.tenant.organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to generate invoices for this tenancy."
            )

        if tenancy.status != Tenancy.Status.ACTIVE:
            raise serializers.ValidationError(
                "Cannot generate an invoice for an inactive tenancy."
            )

        if attrs["billing_month"].day != 1:
            raise serializers.ValidationError({
                "billing_month": "Billing month must be the first day of a month."
            })

        if attrs["due_date"] < attrs["billing_month"]:
            raise serializers.ValidationError({
                "due_date": "Due date cannot be before the billing month."
            })

        return attrs

    def create(self, validated_data):

        tenancy = validated_data["tenancy"]

        try:
            return create_invoice(
                tenancy=tenancy,
                billing_month=validated_data["billing_month"],
                due_date=validated_data["due_date"],
                additional_items=validated_data.get(
                    "additional_items", []
                ),
                discount_amount=validated_data["discount_amount"],
            )

        except IntegrityError:
            raise serializers.ValidationError(
                "An invoice already exists for this tenancy and billing month."
            )



        
class InvoiceItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = InvoiceItem
        fields = [
            "id",
            "description",
            "quantity",
            "unit_price",
            "amount",
        ]


class InvoiceDetailSerializer(serializers.ModelSerializer):

    items = InvoiceItemSerializer(many=True, read_only=True)

    tenant_name = serializers.CharField(
        source="tenancy.tenant.full_name",
        read_only=True,
    )

    room_number = serializers.CharField(
        source="tenancy.room.room_number",
        read_only=True,
    )

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "tenant_name",
            "room_number",
            "billing_month",
            "issue_date",
            "due_date",
            "subtotal",
            "discount_amount",
            "total_amount",
            "status",
            "items",
            "created_at",
        ]

class InvoiceIssueSerializer(serializers.ModelSerializer):

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "status",
        ]
        read_only_fields = fields

    def update(self, instance, validated_data):
        if instance.status != Invoice.Status.DRAFT:
            raise serializers.ValidationError(
                "Only draft invoices can be issued."
            )

        instance.status = Invoice.Status.ISSUED
        instance.save(update_fields=["status", "updated_at"])

        return instance