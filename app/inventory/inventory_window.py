from __future__ import annotations

import os
import webbrowser
import csv
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QAbstractItemView, QFileDialog, QMessageBox,
    QInputDialog, QComboBox, 
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor


from app.inventory.inventory_service import InventoryService

# ── THEME ─────────────────────────────────────────────────────────────────────

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
SUCCESS       = "#22C55E"
DANGER        = "#EF4444"
WARNING       = "#F59E0B"
INFO          = "#38BDF8"

STATUS_BG = {
    "OK":        QColor("#1a3d2b"),
    "LOW STOCK": QColor("#3d2a0a"),
    "OUT":       QColor("#3d1a1a"),
}
STATUS_FG = {
    "OK":        SUCCESS,
    "LOW STOCK": WARNING,
    "OUT":       DANGER,
}

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QLabel#page_title {{
    font-size: 17px;
    font-weight: bold;
    color: {TEXT_MAIN};
}}
QLabel#card_val {{
    font-size: 18px;
    font-weight: bold;
    color: {INFO};
}}
QLabel#card_val_green {{
    font-size: 18px;
    font-weight: bold;
    color: {SUCCESS};
}}
QLabel#card_val_red {{
    font-size: 18px;
    font-weight: bold;
    color: {DANGER};
}}
QLabel#card_val_warn {{
    font-size: 18px;
    font-weight: bold;
    color: {WARNING};
}}
QLabel#card_lbl {{
    font-size: 10px;
    color: {TEXT_SUB};
    letter-spacing: 1px;
}}
QLineEdit, QComboBox {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
}}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid {PRIMARY}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton {{
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#btn_stock_in {{
    background-color: #14532d;
    color: #86efac;
    border: 1px solid {SUCCESS};
}}
QPushButton#btn_stock_in:hover {{ background-color: {SUCCESS}; color: white; }}
QPushButton#btn_stock_out {{
    background-color: #7f1d1d;
    color: #fca5a5;
    border: 1px solid {DANGER};
}}
QPushButton#btn_stock_out:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_low_stock {{
    background-color: #3d2a0a;
    color: #fcd34d;
    border: 1px solid {WARNING};
}}
QPushButton#btn_low_stock:hover {{ background-color: {WARNING}; color: white; }}
QPushButton#btn_export {{
    background-color: #1e3a5f;
    color: #93c5fd;
    border: 1px solid #3b82f6;
}}
QPushButton#btn_export:hover {{ background-color: {PRIMARY}; color: white; }}
QPushButton#btn_print {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_print:hover {{ background-color: {SURFACE_LIGHT}; }}
QPushButton:disabled {{ color: {SURFACE_LIGHT}; border-color: {SURFACE_LIGHT}; }}
QLineEdit#search_bar {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 8px 12px;
}}
QLineEdit#search_bar:focus {{ border: 1px solid {PRIMARY}; }}
QTableWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: none;
    gridline-color: {SURFACE_LIGHT};
    font-size: 12px;
    alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{ padding: 6px 10px; border: none; }}
QTableWidget::item:selected {{ background-color: {PRIMARY}; color: white; }}
QHeaderView::section {{
    background-color: {SURFACE_MID};
    color: {TEXT_SUB};
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid {SURFACE_LIGHT};
}}
QScrollBar:vertical {{
    background: {SURFACE}; width: 6px; border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return f


# ── MAIN WINDOW ───────────────────────────────────────────────────────────────

class InventoryWindow(QWidget):

    COLUMNS = [
        ("ID",               45),
        ("Product",         180),
        ("Category",        110),
        ("Stock",            70),
        ("Min Stock",        80),
        ("Purchase ₹",      100),
        ("Sale ₹",          100),
        ("Inv. Value",      110),
        ("Status",           90),
    ]

    def __init__(self):
        super().__init__()
        self.service = InventoryService()
        self.selected_product_id: int | None = None


        self.setWindowTitle("Inventory Dashboard — Pawar Hardware ERP")
        self.resize(1280, 720)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ── Header ──

        header = QHBoxLayout()
        title = QLabel("📦  Inventory Dashboard")
        title.setObjectName("page_title")

        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")

        self.btn_export = QPushButton("⬇  Export CSV")
        self.btn_export.setObjectName("btn_export")
        self.btn_export.setFixedHeight(34)
        self.btn_export.clicked.connect(self.export_csv)
        
        self.btn_import = QPushButton("📥 Import CSV")
        self.btn_import.setObjectName("btn_import")
        self.btn_import.setFixedHeight(34)
        self.btn_import.clicked.connect(self.import_csv)
        self.btn_print = QPushButton("🖨  Print")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setFixedHeight(34)
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_product)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        header.addWidget(self.btn_export)
        header.addWidget(self.btn_print)
        root.addLayout(header)

        # ── Summary Cards ──
        root.addWidget(self._build_summary_bar())
        root.addWidget(_divider())

        # ── Action + Filter Row ──
        root.addLayout(self._build_action_row())

        # ── Table ──
        root.addWidget(self._build_table())

        self.load_products()

    # ── SUMMARY BAR ───────────────────────────────────────────────────────────

    def _build_summary_bar(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet(f"background-color: {SURFACE_MID}; border-radius: 8px;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 12, 20, 12)
        layout.setSpacing(0)

        cards = [
            ("c_products",  "PRODUCTS",       "card_val"),
            ("c_units",     "TOTAL UNITS",    "card_val"),
            ("c_value",     "INVENTORY VALUE","card_val_green"),
            ("c_low",       "LOW STOCK",      "card_val_warn"),
            ("c_out",       "OUT OF STOCK",   "card_val_red"),
        ]

        self._cards: dict[str, QLabel] = {}
        for i, (key, label, style) in enumerate(cards):
            if i > 0:
                sep = QFrame()
                sep.setFrameShape(QFrame.VLine)
                sep.setStyleSheet(f"color: {SURFACE_LIGHT};")
                layout.addWidget(sep)

            col = QVBoxLayout()
            val = QLabel("—")
            val.setObjectName(style)
            lbl = QLabel(label)
            lbl.setObjectName("card_lbl")
            col.addWidget(val, alignment=Qt.AlignCenter)
            col.addWidget(lbl, alignment=Qt.AlignCenter)
            layout.addLayout(col)
            self._cards[key] = val

        return bar

    def _refresh_cards(self, products):
        total_val  = sum(float(p.purchase_price or 0) * p.stock_quantity for p in products)
        low_count  = sum(1 for p in products if 0 < p.stock_quantity <= p.min_stock_alert)
        out_count  = sum(1 for p in products if p.stock_quantity == 0)
        units      = sum(p.stock_quantity for p in products)

        self._cards["c_products"].setText(str(len(products)))
        self._cards["c_units"].setText(str(units))
        self._cards["c_value"].setText(f"₹{total_val:,.0f}")
        self._cards["c_low"].setText(str(low_count))
        self._cards["c_out"].setText(str(out_count))

    # ── ACTION + FILTER ROW ───────────────────────────────────────────────────

    def _build_action_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search product or category…")
        self.search_input.textChanged.connect(self._on_search)

        self.filter_category = QComboBox()
        self.filter_category.addItem("All Categories")
        self.filter_category.setFixedWidth(160)
        self.filter_category.currentTextChanged.connect(self.load_products)

        self.filter_status = QComboBox()
        self.filter_status.addItems(["All Status", "OK", "Low Stock", "Out of Stock"])
        self.filter_status.setFixedWidth(140)
        self.filter_status.currentTextChanged.connect(self.load_products)

        self.btn_stock_in = QPushButton("➕  Stock In")
        self.btn_stock_in.setObjectName("btn_stock_in")
        self.btn_stock_in.setFixedHeight(36)
        self.btn_stock_in.clicked.connect(self.stock_in)

        self.btn_stock_out = QPushButton("➖  Stock Out")
        self.btn_stock_out.setObjectName("btn_stock_out")
        self.btn_stock_out.setFixedHeight(36)
        self.btn_stock_out.clicked.connect(self.stock_out)

        self.btn_low_stock = QPushButton("⚠  Low Stock List")
        self.btn_low_stock.setObjectName("btn_low_stock")
        self.btn_low_stock.setFixedHeight(36)
        self.btn_low_stock.clicked.connect(self.show_low_stock)

        row.addWidget(self.search_input)
        row.addWidget(self.filter_category)
        row.addWidget(self.filter_status)
        row.addStretch()
        row.addWidget(self.btn_stock_in)
        row.addWidget(self.btn_stock_out)
        row.addWidget(self.btn_low_stock)
        return row

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table(self) -> QTableWidget:
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self._on_row_clicked)

        hh = self.table.horizontalHeader()
        for i, (_, width) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, width)
        hh.setStretchLastSection(True)

        return self.table

    # ── SEARCH DEBOUNCE ───────────────────────────────────────────────────────

    def _on_search(self):
        if not hasattr(self, "_search_timer"):
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_products)
        self._search_timer.start(250)

    # ── LOAD ──────────────────────────────────────────────────────────────────

    def load_products(self):
        try:
            keyword  = self.search_input.text().strip()
            cat      = self.filter_category.currentText()
            status_f = self.filter_status.currentText()

            if keyword:
                products = self.service.search_products(keyword)
            elif cat != "All Categories":
                products = self.service.get_products_by_category(cat)
            else:
                products = self.service.get_all_products()

            # refresh category dropdown without losing selection
            all_cats = self.service.get_all_categories()
            current_cat = self.filter_category.currentText()
            self.filter_category.blockSignals(True)
            self.filter_category.clear()
            self.filter_category.addItem("All Categories")
            self.filter_category.addItems(all_cats)
            idx = self.filter_category.findText(current_cat)
            self.filter_category.setCurrentIndex(idx if idx >= 0 else 0)
            self.filter_category.blockSignals(False)

            # status filter
            if status_f == "Low Stock":
                products = [p for p in products if 0 < p.stock_quantity <= p.min_stock_alert]
            elif status_f == "Out of Stock":
                products = [p for p in products if p.stock_quantity == 0]
            elif status_f == "OK":
                products = [p for p in products if p.stock_quantity > p.min_stock_alert]

            self._fill_table(products)

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _fill_table(self, products):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(products))

        for row, p in enumerate(products):
            inv_val = float(p.purchase_price or 0) * p.stock_quantity

            if p.stock_quantity == 0:
                status = "OUT"
            elif p.stock_quantity <= p.min_stock_alert:
                status = "LOW STOCK"
            else:
                status = "OK"

            # sale_price may or may not exist on the model
            sale_price = getattr(p, "sale_price", None) or getattr(p, "selling_price", None)
            sale_str   = f"₹{float(sale_price):,.2f}" if sale_price else "—"

            values = [
                str(p.product_id),
                p.product_name or "",
                str(p.category or ""),
                str(p.stock_quantity),
                str(p.min_stock_alert),
                f"₹{float(p.purchase_price or 0):,.2f}",
                sale_str,
                f"₹{inv_val:,.2f}",
                status,
            ]

            row_bg = STATUS_BG.get(status)
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if row_bg:
                    item.setBackground(row_bg)
                if col == 8:
                    item.setForeground(QColor(STATUS_FG.get(status, TEXT_MAIN)))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        n = len(products)
        self.record_count.setText(f"{n} product{'s' if n != 1 else ''}")
        self._refresh_cards(products)

    # ── ROW CLICK ─────────────────────────────────────────────────────────────

    def _on_row_clicked(self, row: int, _col: int):
        try:
            self.selected_product_id = int(self.table.item(row, 0).text())
            self.btn_print.setEnabled(True)
        except Exception:
            pass

    # ── STOCK IN / OUT ────────────────────────────────────────────────────────

    def _selected_product_id_from_table(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select Product", "Select a product from the table first.")
            return None
        return int(self.table.item(row, 0).text())

    def stock_in(self):
        pid = self._selected_product_id_from_table()
        if pid is None:
            return
        name = self.table.item(self.table.currentRow(), 1).text()
        qty, ok = QInputDialog.getInt(
        self,
        "Stock In",
        f"Add quantity for:\n{name}",
        1,       # default value
        1,       # minimum
        100000,  # maximum
        1        # step
)
        if ok and qty > 0:
            try:
                self.service.stock_in(pid, qty)
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def stock_out(self):
        pid = self._selected_product_id_from_table()
        if pid is None:
            return
        name = self.table.item(self.table.currentRow(), 1).text()
        qty, ok = QInputDialog.getInt(
    self,
    "Stock Out",
    f"Remove quantity for:\n{name}",
    1,
    1,
    100000,
    1
)
        if ok and qty > 0:
            try:
                self.service.stock_out(pid, qty)
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # ── LOW STOCK DIALOG ──────────────────────────────────────────────────────

    def show_low_stock(self):
        products = self.service.get_low_stock_products()
        if not products:
            QMessageBox.information(self, "Low Stock", "✅ No low stock products.")
            return
        lines = "\n".join(
            f"• {p.product_name}  —  {p.stock_quantity} units  (min: {p.min_stock_alert})"
            for p in products
        )
        QMessageBox.warning(self, f"⚠  Low Stock ({len(products)} items)", lines)

    # ── EXPORT CSV ────────────────────────────────────────────────────────────

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Inventory", "inventory_export.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            rows = self.service.get_inventory_as_dicts()
            if not rows:
                QMessageBox.information(self, "Export", "No products to export.")
                return
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            QMessageBox.information(self, "Exported", f"✅ Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    # ── PRINT ─────────────────────────────────────────────────────────────────

    # inventory_window.py — updated print_product method only (rest of file unchanged)

    def print_product(self):

        if not self.selected_product_id:
            return

        p = self.service.get_product_by_id(
            self.selected_product_id
        )

        if not p:
            return

        from reportlab.lib.pagesizes import A5
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )

        BG_DARK    = colors.HexColor("#0F172A")
        BG_CARD    = colors.HexColor("#1E293B")
        ACCENT     = colors.HexColor("#38BDF8")
        TEXT_WHITE = colors.HexColor("#F1F5F9")
        TEXT_LIGHT = colors.HexColor("#94A3B8")
        BORDER     = colors.HexColor("#334155")
        SUCCESS    = colors.HexColor("#22C55E")

        status_color_map = {
            "OUT OF STOCK": colors.HexColor("#EF4444"),
            "LOW STOCK":    colors.HexColor("#F59E0B"),
            "OK":           SUCCESS,
        }

        inv_val = float(p.purchase_price or 0) * p.stock_quantity

        if p.stock_quantity == 0:
            status = "OUT OF STOCK"
        elif p.stock_quantity <= p.min_stock_alert:
            status = "LOW STOCK"
        else:
            status = "OK"

        status_color = status_color_map.get(status, TEXT_WHITE)

        co_name = ParagraphStyle(
            "co_name", fontSize=16, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_CENTER
        )
        title_style = ParagraphStyle(
            "title", fontSize=11, textColor=ACCENT,
            fontName="Helvetica-Bold", alignment=TA_CENTER, letterSpacing=2
        )
        label_style = ParagraphStyle(
            "label", fontSize=9, textColor=TEXT_LIGHT, fontName="Helvetica"
        )
        value_style = ParagraphStyle(
            "value", fontSize=10, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        stock_style = ParagraphStyle(
            "stock", fontSize=16, textColor=ACCENT,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        value_big_style = ParagraphStyle(
            "value_big", fontSize=14, textColor=SUCCESS,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        status_style = ParagraphStyle(
            "status", fontSize=12, textColor=status_color,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        footer_style = ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        )

        filename = f"Inventory_{p.product_id}.pdf"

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

        header_cell = [
            Paragraph("PAWAR HARDWARE", co_name),
            Spacer(1, 2 * mm),
            Paragraph("PRODUCT STOCK CARD", title_style),
        ]

        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 4 * mm))

        rows = [
            [Paragraph("Product ID", label_style),
             Paragraph(str(p.product_id), value_style)],
            [Paragraph("Product Name", label_style),
             Paragraph(str(p.product_name or "—"), value_style)],
            [Paragraph("Category", label_style),
             Paragraph(str(p.category or "—"), value_style)],
            [Paragraph("Stock Quantity", label_style),
             Paragraph(str(p.stock_quantity), stock_style)],
            [Paragraph("Minimum Stock", label_style),
             Paragraph(str(p.min_stock_alert), value_style)],
            [Paragraph("Purchase Price", label_style),
             Paragraph(f"₹{float(p.purchase_price or 0):,.2f}", value_style)],
        ]

        details_tbl = Table(rows, colWidths=[CW * 0.4, CW * 0.6])
        details_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
            ("LINEBELOW",     (0, 0), (-1, -2), 0.3, BORDER),
        ]))

        elements.append(details_tbl)
        elements.append(Spacer(1, 4 * mm))

        value_status_tbl = Table(
            [
                [Paragraph("INVENTORY VALUE", title_style),
                 Paragraph(f"₹{inv_val:,.2f}", value_big_style)],
                [Paragraph("STATUS", title_style),
                 Paragraph(status, status_style)],
            ],
            colWidths=[CW * 0.4, CW * 0.6],
        )
        value_status_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("LINEABOVE",     (0, 0), (-1, 0), 0.5, ACCENT),
            ("LINEBELOW",     (0, 0), (-1, 0), 0.3, BORDER),
            ("TOPPADDING",    (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))

        elements.append(value_status_tbl)
        elements.append(Spacer(1, 6 * mm))

        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=BORDER)
        )
        elements.append(Spacer(1, 2 * mm))

        elements.append(
            Paragraph(
                f"Printed on {datetime.now().strftime('%d %b %Y %H:%M')}",
                footer_style
            )
        )

        pdf.build(elements, onFirstPage=bg, onLaterPages=bg)

        filepath = os.path.abspath(filename)
        webbrowser.open(filepath)
    def import_csv(self):

        import pandas as pd
    
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select CSV File",
            "",
            "CSV Files (*.csv)"
        )
    
        if not path:
            return
    
        try:
            df = pd.read_csv(path)
    
            imported = 0
    
            for _, row in df.iterrows():
    
                self.service.add_product(
                    {
                        "product_name": str(row["product_name"]),
                        "category": str(row["category"]),
                        "hsn_code": str(row["hsn_code"]),
                        "purchase_price": float(row["purchase_price"]),
                        "selling_price": float(row["selling_price"]),
                        "stock_quantity": int(row["stock_quantity"]),
                        "brand": "",
                        "unit": "PCS",
                        "barcode": "",
                        "gst_percent": 0,
                        "min_stock_alert": 10,
                        "description": ""
                    }
                )
    
                imported += 1
    
            self.load_products()
    
            QMessageBox.information(
                self,
                "Import Success",
                f"{imported} products imported successfully."
            )
    
        except Exception as e:
    
            QMessageBox.critical(
                self,
                "Import Error",
                str(e)
            )