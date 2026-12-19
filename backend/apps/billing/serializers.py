from decimal import Decimal
from unittest import result
from django.db import IntegrityError

from rest_framework import serializers

from apps.tenants.models import Tenancy
from apps.organizations.models import Membership

from .models import Invoice , InvoiceItem
from .services import create_invoice

from .models import Payment
from .payment_services import create_payment

from django.db.models import Sum
from django.utils import timezone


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

    total_paid = serializers.SerializerMethodField()

    outstanding_balance = serializers.SerializerMethodField()

    payment_status = serializers.SerializerMethodField()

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
            "total_paid",
            "outstanding_balance",
            "payment_status",
        ]
    def get_total_paid(self, obj):
        total = obj.payments.filter(
        status=Payment.Status.SUCCESS
    ).aggregate(total=Sum("amount"))["total"]

        return total or Decimal("0.00")


    def get_outstanding_balance(self, obj):
        total_paid = self.get_total_paid(obj)

        return max(
        obj.total_amount - total_paid,
        Decimal("0.00"),
        )


    def get_payment_status(self, obj):
        if obj.status == Invoice.Status.CANCELLED:
            return "CANCELLED"

        total_paid = self.get_total_paid(obj)

        if total_paid >= obj.total_amount:
            return "PAID"

        if total_paid > 0:
            return "PARTIALLY_PAID"

        if obj.due_date < timezone.localdate():
            return "OVERDUE"

        return "UNPAID"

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



class PaymentCreateSerializer(serializers.Serializer):

    invoice = serializers.PrimaryKeyRelatedField(
        queryset=Invoice.objects.all()
    )

    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    payment_method = serializers.ChoiceField(
        choices=Payment.Method.choices
    )

    id = serializers.IntegerField(read_only=True)

    transaction_id = serializers.UUIDField(read_only=True)

    status = serializers.CharField(read_only=True)

    paid_at = serializers.DateTimeField(read_only=True)

    def validate_invoice(self, invoice):
        user = self.context["request"].user

        has_permission = Membership.objects.filter(
            user=user,
            organization=invoice.tenancy.tenant.organization,
            is_active=True,
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).exists()

        if not has_permission:
            raise serializers.ValidationError(
                "You don't have permission to record payments for this invoice."
            )

        return invoice

    def create(self, validated_data):
        try:
            return create_payment(
                invoice=validated_data["invoice"],
                amount=validated_data["amount"],
                payment_method=validated_data["payment_method"],
            )
        except ValueError as error:
            raise serializers.ValidationError(str(error))

class TenantPaymentCreateSerializer(serializers.Serializer):

    invoice = serializers.PrimaryKeyRelatedField(
        queryset=Invoice.objects.all()
    )

    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    payment_method = serializers.ChoiceField(
        choices=Payment.Method.choices
    )

    id = serializers.IntegerField(read_only=True)
    transaction_id = serializers.UUIDField(read_only=True)
    status = serializers.CharField(read_only=True)
    paid_at = serializers.DateTimeField(read_only=True)

    def validate_invoice(self, invoice):
        user = self.context["request"].user

        if invoice.tenancy.tenant.user != user:
            raise serializers.ValidationError(
                "You can only pay your own invoices."
            )

        return invoice

    def create(self, validated_data):
        try:
            return create_payment(
                invoice=validated_data["invoice"],
                amount=validated_data["amount"],
                payment_method=validated_data["payment_method"],
            )
        except ValueError as error:
            raise serializers.ValidationError(str(error))
        
class PaymentHistorySerializer(serializers.ModelSerializer):

    invoice_number = serializers.CharField(
        source="invoice.invoice_number",
        read_only=True,
    )

    tenant_name = serializers.CharField(
        source="invoice.tenancy.tenant.full_name",
        read_only=True,
    )

    class Meta:
        model = Payment
        fields = [
            "id",
            "invoice",
            "invoice_number",
            "tenant_name",
            "amount",
            "payment_method",
            "transaction_id",
            "status",
            "paid_at",
            "created_at",
        ]

class TenantInvoiceSerializer(serializers.ModelSerializer):
    room_number = serializers.CharField(
        source="tenancy.room.room_number",
        read_only=True
    )
    total_paid = serializers.SerializerMethodField()
    outstanding_balance = serializers.SerializerMethodField()
    payment_status = serializers.SerializerMethodField()

    def get_total_paid(self, obj):
    

        result = Payment.objects.filter(
        invoice=obj,
        status=Payment.Status.SUCCESS
        ).aggregate(total=Sum("amount"))

        return result["total"] or 0


    def get_outstanding_balance(self, obj):
        return max(obj.total_amount - self.get_total_paid(obj), 0)


    def get_payment_status(self, obj):
        from django.utils import timezone

        if obj.status == Invoice.Status.CANCELLED:
            return "CANCELLED"

        paid = self.get_total_paid(obj)

        if paid >= obj.total_amount:
            return "PAID"

        if paid > 0:
            return "PARTIALLY_PAID"

        if obj.due_date < timezone.localdate():
            return "OVERDUE"

        return "UNPAID"
    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "billing_month",
            "issue_date",
            "due_date",
            "subtotal",
            "discount_amount",
            "total_amount",
            "status",
            "room_number",
            "total_paid",
            "outstanding_balance",
            "payment_status",
        ]
        read_only_fields = fields

class TenantPaymentHistorySerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(
        source="invoice.invoice_number",
        read_only=True
    )

    billing_month = serializers.DateField(
        source="invoice.billing_month",
        read_only=True
    )

    class Meta:
        model = Payment
        fields = [
            "id",
            "invoice",
            "invoice_number",
            "billing_month",
            "amount",
            "payment_method",
            "transaction_id",
            "status",
            "paid_at",
        ]
        read_only_fields = fields