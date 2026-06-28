# purchase_order_print.py

"""
purchase_order_print.py
Generates a professional PDF for a Purchase Order.
Design mirrors the Pawar Hardware quotation style (dark card, orange accent).
Requires: pip install reportlab --break-system-packages
"""

from __future__ import annotations
import os
import tempfile
import subprocess
import sys

try:
    from reportlab.lib.pagesizes import A4
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install",
                           "reportlab", "--break-system-packages", "-q"])
    from reportlab.lib.pagesizes import A4

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER


BG_DARK    = colors.HexColor("#0d1b2a")
BG_CARD    = colors.HexColor("#1a2740")
BG_ROW_ALT = colors.HexColor("#162235")
ORANGE     = colors.HexColor("#e8620a")
BLUE_ACC   = colors.HexColor("#2563eb")
TEXT_WHITE = colors.HexColor("#f1f5f9")
TEXT_LIGHT = colors.HexColor("#94a3b8")
TEXT_ORANGE= colors.HexColor("#e8620a")
BORDER     = colors.HexColor("#334155")


COMPANY = {
    "name":    "Pawar Hardware",
    "address": "Nanded City, Pune, Maharashtra – 411041",
    "mobile":  "+91 98765 43210",
    "email":   "pawar.hardware@gmail.com",
    "gstin":   "27AABCP1234Z1Z5",
    "website": "pawarwaterproofing.com",
}

STATUS_COLORS = {
    "Draft":     colors.HexColor("#334155"),
    "Sent":      colors.HexColor("#2563eb"),
    "Received":  colors.HexColor("#22c55e"),
    "Cancelled": colors.HexColor("#ef4444"),
}


def _styles():
    def ps(name, **kw):
        return ParagraphStyle(name, **kw)

    return {
        "co_name":    ps("co_name",    fontSize=18, textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", leading=22),
        "co_sub":     ps("co_sub",     fontSize=8,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", leading=12),
        "po_label":   ps("po_label",   fontSize=8,  textColor=ORANGE,
                         fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=12,
                         letterSpacing=2),
        "po_no":      ps("po_no",      fontSize=22, textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=26),
        "po_date":    ps("po_date",    fontSize=8,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", alignment=TA_RIGHT, leading=12),
        "sec_label":  ps("sec_label",  fontSize=7,  textColor=ORANGE,
                         fontName="Helvetica-Bold", leading=10, letterSpacing=1.5),
        "sec_value":  ps("sec_value",  fontSize=10, textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", leading=14),
        "sec_detail": ps("sec_detail", fontSize=8,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", leading=11),
        "col_hdr":    ps("col_hdr",    fontSize=7,  textColor=TEXT_LIGHT,
                         fontName="Helvetica-Bold", letterSpacing=1),
        "item_main":  ps("item_main",  fontSize=9,  textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", leading=12),
        "item_sub":   ps("item_sub",   fontSize=7,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", leading=10),
        "num_normal": ps("num_normal", fontSize=9,  textColor=TEXT_WHITE,
                         fontName="Helvetica", alignment=TA_RIGHT, leading=12),
        "total_lbl":  ps("total_lbl",  fontSize=8,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", alignment=TA_RIGHT, leading=12),
        "total_val":  ps("total_val",  fontSize=9,  textColor=TEXT_WHITE,
                         fontName="Helvetica", alignment=TA_RIGHT, leading=12),
        "grand_lbl":  ps("grand_lbl",  fontSize=10, textColor=ORANGE,
                         fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=14),
        "grand_val":  ps("grand_val",  fontSize=13, textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=16),
        "terms_hdr":  ps("terms_hdr",  fontSize=8,  textColor=ORANGE,
                         fontName="Helvetica-Bold", leading=12),
        "terms_item": ps("terms_item", fontSize=7,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", leading=10),
        "footer_r":   ps("footer_r",   fontSize=8,  textColor=ORANGE,
                         fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=12),
        "sign_lbl":   ps("sign_lbl",   fontSize=8,  textColor=TEXT_LIGHT,
                         fontName="Helvetica", alignment=TA_RIGHT, leading=12),
        "status_txt": ps("status_txt", fontSize=7,  textColor=TEXT_WHITE,
                         fontName="Helvetica-Bold", alignment=TA_CENTER, leading=10,
                         letterSpacing=1),
    }


class PurchaseOrderPrint:

    @staticmethod
    def print_po(po, open_after: bool = True) -> str:
        out_dir = tempfile.gettempdir()
        filename = f"{po.po_no.replace('/', '-')}.pdf"
        out_path = os.path.join(out_dir, filename)

        PurchaseOrderPrint._build_pdf(po, out_path)

        if open_after:
            PurchaseOrderPrint._open_pdf(out_path)

        return out_path

    @staticmethod
    def _open_pdf(path: str):
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    @staticmethod
    def _build_pdf(po, out_path: str):
        W, H = A4
        M = 14 * mm

        st = _styles()
        CW = W - 2 * M

        # ── Build content FIRST, then build PDF once ──────────────────
        story = []
        story += PurchaseOrderPrint._header(po, st, CW)
        story.append(Spacer(1, 4 * mm))
        story += PurchaseOrderPrint._info_row(po, st, CW)
        story.append(Spacer(1, 4 * mm))
        story += PurchaseOrderPrint._items_table(po, st, CW)
        story.append(Spacer(1, 4 * mm))
        story += PurchaseOrderPrint._totals(po, st, CW)
        story.append(Spacer(1, 6 * mm))
        story += PurchaseOrderPrint._footer(po, st, CW)

        def bg(canvas, doc):
            canvas.saveState()
            canvas.setFillColor(BG_DARK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.restoreState()

        doc = SimpleDocTemplate(
            out_path,
            pagesize=A4,
            leftMargin=M, rightMargin=M,
            topMargin=M, bottomMargin=M,
        )

        doc.build(
            story,
            onFirstPage=bg,
            onLaterPages=bg,
        )

    @staticmethod
    def _header(po, st, CW):
        po_date_str = (
            po.po_date.strftime("%d %B %Y")
            if po.po_date else "—"
        )
        status      = po.status or "Draft"
        status_col  = STATUS_COLORS.get(status, BORDER)

        left_data = [
            [_orange_box(), Paragraph(f"<b>{COMPANY['name']}</b>", st["co_name"])],
            ["",            Paragraph(COMPANY["address"], st["co_sub"])],
            ["",            Paragraph(
                f"&#9990; {COMPANY['mobile']}  &nbsp; ✉ {COMPANY['email']}",
                st["co_sub"])],
            ["",            Paragraph(f"GST: {COMPANY['gstin']}", st["co_sub"])],
        ]
        left_tbl = Table(left_data, colWidths=[10 * mm, CW * 0.45])
        left_tbl.setStyle(TableStyle([
            ("SPAN",        (0, 0), (0, 3)),
            ("VALIGN",      (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING",(0, 0), (-1, -1), 0),
            ("BOTTOMPADDING",(0,0), (-1, -1), 2),
        ]))

        right_rows = [
            [Paragraph("PURCHASE ORDER", st["po_label"])],
            [Paragraph(po.po_no or "—", st["po_no"])],
            [Paragraph(f"Date: {po_date_str}", st["po_date"])],
            [_status_badge(status, status_col)],
        ]
        right_tbl = Table(right_rows, colWidths=[CW * 0.45])
        right_tbl.setStyle(TableStyle([
            ("ALIGN",       (0, 0), (-1, -1), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING",(0, 0), (-1, -1), 0),
            ("BOTTOMPADDING",(0,0), (-1, -1), 3),
        ]))

        header_tbl = Table(
            [[left_tbl, right_tbl]],
            colWidths=[CW * 0.55, CW * 0.45],
        )
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, -1), BG_CARD),
            ("ROUNDEDCORNERS", (0, 0), (-1, -1), [6, 6, 6, 6]),
            ("TOPPADDING",  (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING",(0,0), (-1, -1), 10),
            ("LEFTPADDING", (0, 0), (0, -1), 12),
            ("RIGHTPADDING",(1, 0), (1, -1), 12),
            ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ]))
        return [header_tbl]

    @staticmethod
    def _info_row(po, st, CW):
        delivery_str = (
            po.delivery_date.strftime("%d %B %Y")
            if po.delivery_date else "As agreed"
        )

        def cell(label, *lines):
            parts = [Paragraph(label, st["sec_label"])]
            for i, line in enumerate(lines):
                s = st["sec_value"] if i == 0 else st["sec_detail"]
                parts.append(Paragraph(line or "—", s))
            return parts

        col_w = CW / 3

        data = [[
            cell("BILL TO",
                 po.supplier_name or "—",
                 po.supplier_mobile or ""),
            cell("DELIVERY DATE",
                 delivery_str,
                 po.remarks or ""),
            cell("SUPPLIER GST",
                 po.supplier_gstin or "Not provided",
                 po.supplier_addr or ""),
        ]]

        tbl = Table(data, colWidths=[col_w] * 3)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",   (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
            ("LEFTPADDING",  (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("LINEAFTER",    (0, 0), (1, -1), 0.5, BORDER),
            ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ]))
        return [tbl]

    @staticmethod
    def _items_table(po, st, CW):
        cw = [
            8  * mm,
            CW - 8*mm - 20*mm - 18*mm - 22*mm - 16*mm - 24*mm,
            20 * mm,
            18 * mm,
            22 * mm,
            16 * mm,
            24 * mm,
        ]

        hdr = [
            Paragraph("#",                 st["col_hdr"]),
            Paragraph("PRODUCT / DESCRIPTION", st["col_hdr"]),
            Paragraph("QTY",               st["col_hdr"]),
            Paragraph("UNIT",              st["col_hdr"]),
            Paragraph("RATE (₹)",          st["col_hdr"]),
            Paragraph("GST %",             st["col_hdr"]),
            Paragraph("AMOUNT (₹)",        st["col_hdr"]),
        ]

        rate   = float(po.rate or 0)
        qty    = int(po.quantity or 0)
        gst_pc = float(po.gst_percent or 0)
        subtot = round(qty * rate, 2)

        product_cell = [
            Paragraph(po.product_name or "—", st["item_main"]),
        ]
        if po.hsn_code:
            product_cell.append(Paragraph(f"HSN: {po.hsn_code}", st["item_sub"]))

        row = [
            Paragraph("01", st["num_normal"]),
            product_cell,
            Paragraph(str(qty), st["num_normal"]),
            Paragraph(po.unit or "PCS", st["num_normal"]),
            Paragraph(f"₹{rate:,.2f}", st["num_normal"]),
            Paragraph(f"{gst_pc:.0f}%", st["num_normal"]),
            Paragraph(f"₹{subtot:,.2f}", st["num_normal"]),
        ]

        tbl = Table([hdr, row], colWidths=cw, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, 0), BG_CARD),
            ("LINEBELOW",    (0, 0), (-1, 0), 0.5, ORANGE),
            ("TOPPADDING",   (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING",(0, 0), (-1, 0), 8),
            ("LEFTPADDING",  (0, 0), (-1, 0), 6),
            ("RIGHTPADDING", (0, 0), (-1, 0), 6),
            ("BACKGROUND",   (0, 1), (-1, -1), BG_DARK),
            ("TOPPADDING",   (0, 1), (-1, -1), 10),
            ("BOTTOMPADDING",(0, 1), (-1, -1), 10),
            ("LEFTPADDING",  (0, 1), (-1, -1), 6),
            ("RIGHTPADDING", (0, 1), (-1, -1), 6),
            ("LINEBELOW",    (0, 1), (-1, -1), 0.3, BORDER),
            ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN",        (0, 0), (-1, -1), "LEFT"),
            ("ALIGN",        (2, 0), (-1, -1), "RIGHT"),
        ]))
        return [tbl]

    @staticmethod
    def _totals(po, st, CW):
        rate    = float(po.rate or 0)
        qty     = int(po.quantity or 0)
        gst_pc  = float(po.gst_percent or 0)
        subtot  = round(qty * rate, 2)
        gst_amt = round(subtot * gst_pc / 100, 2)
        grand   = round(subtot + gst_amt, 2)

        label_w = CW * 0.55
        val_w   = CW * 0.45

        rows = [
            [Paragraph("Subtotal",               st["total_lbl"]),
             Paragraph(f"₹{subtot:,.2f}",        st["total_val"])],
            [Paragraph(f"GST ({gst_pc:.0f}%)",   st["total_lbl"]),
             Paragraph(f"₹{gst_amt:,.2f}",       st["total_val"])],
            [Paragraph("Grand Total",             st["grand_lbl"]),
             Paragraph(f"₹{grand:,.2f}",         st["grand_val"])],
        ]

        tbl = Table(rows, colWidths=[label_w, val_w])
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 1), BG_CARD),
            ("BACKGROUND",    (0, 2), (-1, 2), BG_CARD),
            ("LINEABOVE",     (0, 2), (-1, 2), 0.5, ORANGE),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
            ("ALIGN",         (0, 0), (-1, -1), "RIGHT"),
        ]))
        return [tbl]

    @staticmethod
    def _footer(po, st, CW):
        terms = [
            "• Prices valid for 7 days from PO date.",
            "• Subject to availability of stock.",
            "• Payment: Cash / UPI / Bank Transfer.",
            "• Goods once received will not be taken back.",
        ]

        terms_cell = [Paragraph("Terms &amp; Conditions:", st["terms_hdr"])]
        for t in terms:
            terms_cell.append(Paragraph(t, st["terms_item"]))

        right_cell = [
            Paragraph(f"For {COMPANY['name']}", st["footer_r"]),
            Spacer(1, 14 * mm),
            Paragraph("Authorised Signatory", st["sign_lbl"]),
        ]

        tbl = Table(
            [[terms_cell, right_cell]],
            colWidths=[CW * 0.6, CW * 0.4],
        )
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
            ("LEFTPADDING",   (0, 0), (0, -1), 14),
            ("RIGHTPADDING",  (1, 0), (1, -1), 14),
            ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ]))
        return [tbl]


def _orange_box():
    from reportlab.platypus import Flowable

    class OrangeBox(Flowable):
        def __init__(self, size=9 * mm):
            Flowable.__init__(self)
            self.size = size
            self.width = size
            self.height = size

        def draw(self):
            c = self.canv
            c.setFillColor(ORANGE)
            c.roundRect(0, 0, self.size, self.size, 2 * mm, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 14)
            c.drawCentredString(self.size / 2, self.size / 4, "🔧")

    return OrangeBox()


def _status_badge(text: str, bg_color):
    from reportlab.platypus import Flowable

    class Badge(Flowable):
        def __init__(self, label, color, w=22 * mm, h=5 * mm):
            Flowable.__init__(self)
            self.label = label
            self.color = color
            self.width = w
            self.height = h

        def wrap(self, availW, availH):
            return self.width, self.height

        def draw(self):
            c = self.canv
            c.setFillColor(self.color)
            c.roundRect(0, 0, self.width, self.height, 2, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 6)
            c.drawCentredString(self.width / 2, self.height / 4 + 0.5,
                                self.label.upper())

    return Badge(text, bg_color)