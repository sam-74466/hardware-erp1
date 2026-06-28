# stock_report_print.py

import os
import webbrowser
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

BG_DARK    = colors.HexColor("#0d1b2a")
BG_CARD    = colors.HexColor("#1a2740")
ORANGE     = colors.HexColor("#e8620a")
TEXT_WHITE = colors.HexColor("#f1f5f9")
TEXT_LIGHT = colors.HexColor("#94a3b8")
BORDER     = colors.HexColor("#334155")
RED        = colors.HexColor("#ef4444")

COMPANY = {
    "name":    "Pawar Hardware",
    "address": "Nanded City, Pune, Maharashtra – 411041",
}


def _styles():

    return {

        "co_name": ParagraphStyle(
            "co_name", fontSize=18, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", leading=22, alignment=TA_CENTER
        ),

        "co_sub": ParagraphStyle(
            "co_sub", fontSize=8, textColor=TEXT_LIGHT,
            fontName="Helvetica", leading=12, alignment=TA_CENTER
        ),

        "title": ParagraphStyle(
            "title", fontSize=12, textColor=ORANGE,
            fontName="Helvetica-Bold", alignment=TA_CENTER, letterSpacing=2
        ),

        "col_hdr": ParagraphStyle(
            "col_hdr", fontSize=8, textColor=colors.white,
            fontName="Helvetica-Bold"
        ),

        "cell": ParagraphStyle(
            "cell", fontSize=8, textColor=TEXT_WHITE,
            fontName="Helvetica"
        ),

        "cell_low": ParagraphStyle(
            "cell_low", fontSize=8, textColor=RED,
            fontName="Helvetica-Bold"
        ),

        "footer": ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        ),
    }


class StockReportPrint:

    @staticmethod
    def print_stock(products):

        st = _styles()

        filename = "Stock_Report.pdf"

        W, H = A4
        M = 14 * mm
        CW = W - 2 * M

        def bg(canvas, doc):
            canvas.saveState()
            canvas.setFillColor(BG_DARK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.restoreState()

        pdf = SimpleDocTemplate(
            filename, pagesize=A4,
            leftMargin=M, rightMargin=M,
            topMargin=M, bottomMargin=M,
        )

        elements = []

        # ── Header card ──────────────────────────────────────────────
        header_cell = [
            Paragraph(f"<b>{COMPANY['name']}</b>", st["co_name"]),
            Paragraph(COMPANY["address"], st["co_sub"]),
            Spacer(1, 3 * mm),
            Paragraph("CURRENT STOCK REPORT", st["title"]),
        ]

        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",   (0, 0), (-1, -1), 14),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 14),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 6 * mm))

        # ── Items table ──────────────────────────────────────────────
        hdr = [
            Paragraph("PRODUCT", st["col_hdr"]),
            Paragraph("STOCK", st["col_hdr"]),
            Paragraph("PURCHASE ₹", st["col_hdr"]),
            Paragraph("SELLING ₹", st["col_hdr"]),
            Paragraph("GST %", st["col_hdr"]),
        ]

        data = [hdr]

        for product in products:

            low_stock = (
                int(getattr(product, "stock_quantity", 0) or 0)
                <= int(getattr(product, "min_stock_alert", 10) or 10)
            )

            stock_style = st["cell_low"] if low_stock else st["cell"]

            data.append([
                Paragraph(str(product.product_name), st["cell"]),
                Paragraph(str(product.stock_quantity), stock_style),
                Paragraph(f"₹{float(product.purchase_price or 0):,.2f}", st["cell"]),
                Paragraph(f"₹{float(product.selling_price or 0):,.2f}", st["cell"]),
                Paragraph(f"{float(product.gst_percent or 0):.0f}%", st["cell"]),
            ])

        cw = [CW * 0.35, CW * 0.15, CW * 0.18, CW * 0.18, CW * 0.14]

        table = Table(data, colWidths=cw, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), BG_CARD),
            ("LINEBELOW",     (0, 0), (-1, 0), 0.5, ORANGE),
            ("TOPPADDING",    (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND",    (0, 1), (-1, -1), BG_DARK),
            ("TOPPADDING",    (0, 1), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
            ("LINEBELOW",     (0, 1), (-1, -1), 0.3, BORDER),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 8 * mm))

        # ── Footer ───────────────────────────────────────────────────
        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=BORDER)
        )
        elements.append(Spacer(1, 2 * mm))

        elements.append(
            Paragraph(
                f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M')} | "
                f"Total Products: {len(products)}",
                st["footer"]
            )
        )

        pdf.build(elements, onFirstPage=bg, onLaterPages=bg)

        filepath = os.path.abspath(filename)
        webbrowser.open(filepath)

        return filepath