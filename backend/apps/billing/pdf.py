from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def generate_invoice_pdf(invoice):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=22,
        spaceAfter=20,
    )

    normal_style = styles["Normal"]

    elements = []

    # Invoice heading
    elements.append(
        Paragraph("RENT INVOICE", title_style)
    )

    elements.append(Spacer(1, 10))

    # Invoice information
    invoice_data = [
        ["Invoice Number:", invoice.invoice_number],
        ["Billing Month:", invoice.billing_month.strftime("%B %Y")],
        ["Issue Date:", invoice.issue_date.strftime("%d-%m-%Y")],
        ["Due Date:", invoice.due_date.strftime("%d-%m-%Y")],
        ["Status:", invoice.status],
    ]

    invoice_table = Table(invoice_data, colWidths=[45 * mm, 100 * mm])

    invoice_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ])
    )

    elements.append(invoice_table)
    elements.append(Spacer(1, 20))

    # Tenant information
    tenant = invoice.tenancy.tenant
    room = invoice.tenancy.room

    elements.append(
        Paragraph("<b>Tenant Details</b>", styles["Heading2"])
    )

    elements.append(
        Paragraph(f"Name: {tenant.full_name}", normal_style)
    )

    elements.append(
        Paragraph(f"Room Number: {room.room_number}", normal_style)
    )

    elements.append(Spacer(1, 20))

    # Invoice items
    elements.append(
        Paragraph("<b>Charge Breakdown</b>", styles["Heading2"])
    )

    item_data = [
        ["Description", "Quantity", "Unit Price", "Amount"]
    ]

    for item in invoice.items.all():
        item_data.append([
            item.description,
            str(item.quantity),
            f"Rs. {item.unit_price:.2f}",
            f"Rs. {item.amount:.2f}",
        ])

    items_table = Table(
        item_data,
        colWidths=[65 * mm, 25 * mm, 35 * mm, 35 * mm],
    )

    items_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263445")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
        ])
    )

    elements.append(items_table)
    elements.append(Spacer(1, 20))

    # Invoice totals
    totals_data = [
        ["Subtotal:", f"Rs. {invoice.subtotal:.2f}"],
        ["Discount:", f"Rs. {invoice.discount_amount:.2f}"],
        ["Total Payable:", f"Rs. {invoice.total_amount:.2f}"],
    ]

    totals_table = Table(
        totals_data,
        colWidths=[110 * mm, 50 * mm],
    )

    totals_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ])
    )

    elements.append(totals_table)

    # Generate PDF
    document.build(elements)

    buffer.seek(0)

    return buffer


def generate_payment_receipt_pdf(payment):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReceiptTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=22,
        spaceAfter=20,
    )

    elements = []

    invoice = payment.invoice
    tenant = invoice.tenancy.tenant
    room = invoice.tenancy.room

    elements.append(
        Paragraph("PAYMENT RECEIPT", title_style)
    )

    elements.append(Spacer(1, 20))

    receipt_data = [
        ["Transaction ID:", str(payment.transaction_id)],
        ["Invoice Number:", invoice.invoice_number],
        ["Tenant Name:", tenant.full_name],
        ["Room Number:", room.room_number],
        ["Amount Paid:", f"Rs. {payment.amount:.2f}"],
        ["Payment Method:", payment.payment_method],
        ["Payment Status:", payment.status],
        [
            "Payment Date:",
            payment.paid_at.strftime("%d-%m-%Y %H:%M")
            if payment.paid_at else "Not paid",
        ],
    ]

    receipt_table = Table(
        receipt_data,
        colWidths=[50 * mm, 105 * mm],
    )

    receipt_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.grey),
        ])
    )

    elements.append(receipt_table)
    elements.append(Spacer(1, 30))

    elements.append(
        Paragraph(
            "Thank you. This document confirms the recorded payment.",
            styles["Normal"],
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer