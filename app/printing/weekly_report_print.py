# weekly_report_print.py

import os
import webbrowser
from datetime import datetime

from reportlab.lib.pagesizes import A4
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

BG_DARK    = colors.HexColor("#0d1b2a")
BG_CARD    = colors.HexColor("#1a2740")
ORANGE     = colors.HexColor("#e8620a")
TEXT_WHITE = colors.HexColor("#f1f5f9")
TEXT_LIGHT = colors.HexColor("#94a3b8")
BORDER     = colors.HexColor("#334155")
GREEN      = colors.HexColor("#22c55e")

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

        "label": ParagraphStyle(
            "label", fontSize=9, textColor=TEXT_LIGHT,
            fontName="Helvetica"
        ),

        "value": ParagraphStyle(
            "value", fontSize=11, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        ),

        "profit_label": ParagraphStyle(
            "profit_label", fontSize=10, textColor=ORANGE,
            fontName="Helvetica-Bold"
        ),

        "profit_value": ParagraphStyle(
            "profit_value", fontSize=14, textColor=GREEN,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        ),

        "footer": ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        ),
    }


class WeeklyReportPrint:

    @staticmethod
    def print_report(
        total_sales,
        total_purchase,
        total_expense,
        profit
    ):

        st = _styles()

        filename = "Weekly_Report.pdf"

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
            Paragraph(
                f"WEEKLY BUSINESS REPORT — "
                f"{datetime.now().strftime('Week of %d %B %Y')}",
                st["title"]
            ),
        ]

        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",   (0, 0), (-1, -1), 14),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 14),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 6 * mm))

        # ── Summary rows ─────────────────────────────────────────────
        rows = [
            [Paragraph("Weekly Sales", st["label"]),
             Paragraph(f"₹{float(total_sales):,.2f}", st["value"])],
            [Paragraph("Weekly Purchase", st["label"]),
             Paragraph(f"₹{float(total_purchase):,.2f}", st["value"])],
            [Paragraph("Weekly Expense", st["label"]),
             Paragraph(f"₹{float(total_expense):,.2f}", st["value"])],
        ]

        summary_tbl = Table(rows, colWidths=[CW * 0.6, CW * 0.4])
        summary_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LEFTPADDING",   (0, 0), (-1, -1), 14),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
            ("LINEBELOW",     (0, 0), (-1, -2), 0.3, BORDER),
        ]))

        elements.append(summary_tbl)
        elements.append(Spacer(1, 4 * mm))

        # ── Profit highlight ─────────────────────────────────────────
        profit_tbl = Table(
            [[
                Paragraph("NET PROFIT", st["profit_label"]),
                Paragraph(f"₹{float(profit):,.2f}", st["profit_value"]),
            ]],
            colWidths=[CW * 0.6, CW * 0.4],
        )

        profit_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("LINEABOVE",     (0, 0), (-1, 0), 0.5, ORANGE),
            ("TOPPADDING",    (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING",   (0, 0), (-1, -1), 14),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ]))

        elements.append(profit_tbl)
        elements.append(Spacer(1, 8 * mm))

        # ── Footer ───────────────────────────────────────────────────
        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=BORDER)
        )
        elements.append(Spacer(1, 2 * mm))

        elements.append(
            Paragraph(
                f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                st["footer"]
            )
        )

        pdf.build(elements, onFirstPage=bg, onLaterPages=bg)

        filepath = os.path.abspath(filename)
        webbrowser.open(filepath)

        return filepath