# invoice_pdf.py

import os
import webbrowser
from datetime import datetime

from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

# ── Palette (matches Purchase Order theme) ───────────────────────────────────
BG_DARK    = colors.HexColor("#0d1b2a")
BG_CARD    = colors.HexColor("#1a2740")
ORANGE     = colors.HexColor("#e8620a")
TEXT_WHITE = colors.HexColor("#f1f5f9")
TEXT_LIGHT = colors.HexColor("#94a3b8")
BORDER     = colors.HexColor("#334155")

COMPANY = {
    "name":    "Pawar Hardware",
    "address": "Nanded City, Pune, Maharashtra – 411041",
    "mobile":  "+91 98765 43210",
    "email":   "pawar.hardware@gmail.com",
    "gstin":   "27AABCP1234Z1Z5",
}


def safe_text(value, default=""):
    if value is None:
        return default
    return str(value)


def _styles():

    return {

        "co_name": ParagraphStyle(
            "co_name", fontSize=18, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", leading=22
        ),

        "co_sub": ParagraphStyle(
            "co_sub", fontSize=8, textColor=TEXT_LIGHT,
            fontName="Helvetica", leading=12
        ),

        "inv_label": ParagraphStyle(
            "inv_label", fontSize=8, textColor=ORANGE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT,
            leading=12, letterSpacing=2
        ),

        "inv_no": ParagraphStyle(
            "inv_no", fontSize=20, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=24
        ),

        "inv_date": ParagraphStyle(
            "inv_date", fontSize=8, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_RIGHT, leading=12
        ),

        "sec_label": ParagraphStyle(
            "sec_label", fontSize=7, textColor=ORANGE,
            fontName="Helvetica-Bold", leading=10, letterSpacing=1.5
        ),

        "sec_value": ParagraphStyle(
            "sec_value", fontSize=10, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", leading=14
        ),

        "col_hdr": ParagraphStyle(
            "col_hdr", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica-Bold", letterSpacing=1
        ),

        "item_main": ParagraphStyle(
            "item_main", fontSize=9, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", leading=12
        ),

        "num_normal": ParagraphStyle(
            "num_normal", fontSize=9, textColor=TEXT_WHITE,
            fontName="Helvetica", alignment=TA_RIGHT, leading=12
        ),

        "total_lbl": ParagraphStyle(
            "total_lbl", fontSize=8, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_RIGHT, leading=12
        ),

        "total_val": ParagraphStyle(
            "total_val", fontSize=9, textColor=TEXT_WHITE,
            fontName="Helvetica", alignment=TA_RIGHT, leading=12
        ),

        "grand_lbl": ParagraphStyle(
            "grand_lbl", fontSize=10, textColor=ORANGE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=14
        ),

        "grand_val": ParagraphStyle(
            "grand_val", fontSize=13, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=16
        ),

        "thanks": ParagraphStyle(
            "thanks", fontSize=11, textColor=ORANGE,
            fontName="Helvetica-Bold", alignment=TA_CENTER
        ),

        "footer": ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        ),
    }


class InvoicePDF:

    @staticmethod
    def generate(sale):

        st = _styles()

        filename = f"Invoice_{safe_text(sale.invoice_no)}.pdf"

        W, H = A5
        M = 10 * mm
        CW = W - 2 * M

        def bg(canvas, doc):
            canvas.saveState()
            canvas.setFillColor(BG_DARK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.restoreState()

        pdf = SimpleDocTemplate(
            filename, pagesize=A5,
            leftMargin=M, rightMargin=M,
            topMargin=M, bottomMargin=M,
        )

        elements = []

        sale_date = ""
        if getattr(sale, "sale_date", None):
            try:
                sale_date = sale.sale_date.strftime("%d %B %Y")
            except Exception:
                sale_date = str(sale.sale_date)

        # ── Header card ──────────────────────────────────────────────
        left_cell = [
            Paragraph(f"<b>{COMPANY['name']}</b>", st["co_name"]),
            Paragraph(COMPANY["address"], st["co_sub"]),
            Paragraph(f"☏ {COMPANY['mobile']}", st["co_sub"]),
            Paragraph(f"GST: {COMPANY['gstin']}", st["co_sub"]),
        ]

        right_cell = [
            Paragraph("TAX INVOICE", st["inv_label"]),
            Paragraph(safe_text(sale.invoice_no, "—"), st["inv_no"]),
            Paragraph(f"Date: {sale_date}", st["inv_date"]),
        ]

        header_tbl = Table(
            [[left_cell, right_cell]],
            colWidths=[CW * 0.55, CW * 0.45],
        )

        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",   (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
            ("LEFTPADDING",  (0, 0), (0, -1), 12),
            ("RIGHTPADDING", (1, 0), (1, -1), 12),
            ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 4 * mm))

        # ── Customer / payment info ─────────────────────────────────
        info_cell = [
            Paragraph("BILL TO", st["sec_label"]),
            Paragraph(safe_text(sale.customer_name, "—"), st["sec_value"]),
            Paragraph(
                f"Payment Mode: {safe_text(sale.payment_mode, 'Cash')}",
                st["co_sub"]
            ),
        ]

        info_tbl = Table([[info_cell]], colWidths=[CW])
        info_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",   (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
            ("LEFTPADDING",  (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ]))

        elements.append(info_tbl)
        elements.append(Spacer(1, 4 * mm))

        # ── Items table ──────────────────────────────────────────────
        cw = [
            CW * 0.28, CW * 0.12, CW * 0.10,
            CW * 0.14, CW * 0.10, CW * 0.12, CW * 0.14
        ]

        hdr = [
            Paragraph("PRODUCT", st["col_hdr"]),
            Paragraph("HSN", st["col_hdr"]),
            Paragraph("QTY", st["col_hdr"]),
            Paragraph("RATE (₹)", st["col_hdr"]),
            Paragraph("GST %", st["col_hdr"]),
            Paragraph("GST (₹)", st["col_hdr"]),
            Paragraph("AMOUNT (₹)", st["col_hdr"]),
        ]

        row = [
            Paragraph(safe_text(sale.product_name, "—"), st["item_main"]),
            Paragraph(safe_text(sale.hsn_code, "-"), st["num_normal"]),
            Paragraph(str(sale.quantity or 0), st["num_normal"]),
            Paragraph(f"₹{float(sale.rate or 0):,.2f}", st["num_normal"]),
            Paragraph(f"{float(sale.gst_percent or 0):.0f}%", st["num_normal"]),
            Paragraph(f"₹{float(sale.gst_amount or 0):,.2f}", st["num_normal"]),
            Paragraph(f"₹{float(sale.total_amount or 0):,.2f}", st["num_normal"]),
        ]

        items_tbl = Table([hdr, row], colWidths=cw, repeatRows=1)
        items_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), BG_CARD),
            ("LINEBELOW",     (0, 0), (-1, 0), 0.5, ORANGE),
            ("TOPPADDING",    (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND",    (0, 1), (-1, -1), BG_DARK),
            ("TOPPADDING",    (0, 1), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 10),
            ("LINEBELOW",     (0, 1), (-1, -1), 0.3, BORDER),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        ]))

        elements.append(items_tbl)
        elements.append(Spacer(1, 4 * mm))

        # ── Totals ───────────────────────────────────────────────────
        totals_tbl = Table(
            [
                [Paragraph("Subtotal", st["total_lbl"]),
                 Paragraph(f"₹{float(sale.subtotal or 0):,.2f}", st["total_val"])],
                [Paragraph("GST", st["total_lbl"]),
                 Paragraph(f"₹{float(sale.gst_amount or 0):,.2f}", st["total_val"])],
                [Paragraph("Grand Total", st["grand_lbl"]),
                 Paragraph(f"₹{float(sale.total_amount or 0):,.2f}", st["grand_val"])],
            ],
            colWidths=[CW * 0.55, CW * 0.45],
        )

        totals_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 1), BG_CARD),
            ("BACKGROUND",    (0, 2), (-1, 2), BG_CARD),
            ("LINEABOVE",     (0, 2), (-1, 2), 0.5, ORANGE),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))

        elements.append(totals_tbl)
        elements.append(Spacer(1, 6 * mm))

        # ── Footer ───────────────────────────────────────────────────
        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=BORDER)
        )
        elements.append(Spacer(1, 2 * mm))

        elements.append(
            Paragraph("Thank You For Your Business!", st["thanks"])
        )

        elements.append(
            Paragraph(
                f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                st["footer"]
            )
        )

        pdf.build(elements, onFirstPage=bg, onLaterPages=bg)

        filepath = os.path.abspath(filename)
        webbrowser.open_new(filepath)

        return filepath