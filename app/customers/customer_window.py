from __future__ import annotations

import csv
import os
import webbrowser
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QSplitter, QScrollArea, QTextEdit,
    QAbstractItemView, QComboBox, QCheckBox, QFileDialog,
    QSizePolicy, QGridLayout
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont


from app.customers.customer_service import CustomerService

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

TYPE_COLORS = {
    "Retail":      "#1e3a5f",
    "Wholesale":   "#1a3d2b",
    "Contractor":  "#3d2a0a",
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
QLabel#section_label {{
    font-size: 10px;
    font-weight: bold;
    color: {TEXT_SUB};
    letter-spacing: 2px;
    padding-top: 8px;
}}
QLabel#field_label {{
    font-size: 12px;
    color: {TEXT_SUB};
    padding-top: 4px;
}}
QLabel#badge_retail     {{ color: #60a5fa; font-size: 11px; font-weight: bold; }}
QLabel#badge_wholesale  {{ color: {SUCCESS}; font-size: 11px; font-weight: bold; }}
QLabel#badge_contractor {{ color: {WARNING}; font-size: 11px; font-weight: bold; }}
QLineEdit, QTextEdit, QComboBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
    border: 1px solid {PRIMARY};
}}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
}}
QCheckBox {{ color: {TEXT_SUB}; spacing: 8px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 4px;
    background: {SURFACE};
}}
QCheckBox::indicator:checked {{
    background-color: {SUCCESS};
    border-color: {SUCCESS};
}}
QPushButton {{
    border-radius: 6px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#btn_save {{
    background-color: {PRIMARY};
    color: white;
    border: none;
}}
QPushButton#btn_save:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_update {{
    background-color: #0d7a3e;
    color: white;
    border: none;
}}
QPushButton#btn_update:hover {{ background-color: #0a6232; }}
QPushButton#btn_delete {{
    background-color: #7f1d1d;
    color: #fca5a5;
    border: 1px solid {DANGER};
}}
QPushButton#btn_delete:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_clear {{
    background-color: transparent;
    color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_clear:hover {{ background-color: {SURFACE_LIGHT}; color: {TEXT_MAIN}; }}
QPushButton#btn_export {{
    background-color: #14532d;
    color: #86efac;
    border: 1px solid {SUCCESS};
}}
QPushButton#btn_export:hover {{ background-color: {SUCCESS}; color: white; }}
QPushButton#btn_print {{
    background-color: #1e3a5f;
    color: #93c5fd;
    border: 1px solid #3b82f6;
}}
QPushButton#btn_print:hover {{ background-color: #2563eb; color: white; }}
QPushButton:disabled {{ color: {SURFACE_LIGHT}; }}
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
QSplitter::handle {{ background-color: {SURFACE_LIGHT}; width: 2px; }}
QScrollBar:vertical {{
    background: {SURFACE}; width: 6px; border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _lbl(text: str, kind: str = "field_label") -> QLabel:
    l = QLabel(text)
    l.setObjectName(kind)
    return l


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return f


# ── MAIN WINDOW ───────────────────────────────────────────────────────────────

class CustomerWindow(QWidget):

    COLUMNS = [
        ("ID",           40),
        ("Name",        150),
        ("Type",         90),
        ("Mobile",       100),
        ("WhatsApp",     100),
        ("Email",        140),
        ("City",          80),
        ("GST No.",      120),
        ("Credit Limit", 100),
        ("Outstanding",  100),
        ("Status",        70),
        ("Created",       90),
    ]

    def __init__(self):
        super().__init__()
        self.service = CustomerService()
        self.selected_customer_id: int | None = None

        self.setWindowTitle("Customer Management — Pawar Hardware ERP")
        self.resize(1280, 720)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("👥  Customer Management")
        title.setObjectName("page_title")
        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")

        self.btn_export = QPushButton("⬇  Export CSV")
        self.btn_export.setObjectName("btn_export")
        self.btn_export.setFixedHeight(34)
        self.btn_export.clicked.connect(self.export_csv)

        self.btn_print = QPushButton("🖨  Print Card")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setFixedHeight(34)
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_customer_card)

        self.chk_active_only = QCheckBox("Active only")
        self.chk_active_only.setChecked(False)
        self.chk_active_only.stateChanged.connect(self.load_customers)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.chk_active_only)
        header.addWidget(self.record_count)
        header.addWidget(self.btn_export)
        header.addWidget(self.btn_print)
        root.addLayout(header)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form())
        splitter.addWidget(self._build_table())
        splitter.setSizes([340, 940])
        root.addWidget(splitter)

        self.load_customers()

    # ── FORM ──────────────────────────────────────────────────────────────────

    def _build_form(self) -> QWidget:
        outer = QWidget()
        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        form_widget = QWidget()
        form = QVBoxLayout(form_widget)
        form.setContentsMargins(14, 14, 14, 14)
        form.setSpacing(4)

        # ── Identity ──
        form.addWidget(_lbl("CUSTOMER DETAILS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Name *"))
        self.f_name = QLineEdit()
        self.f_name.setPlaceholderText("Full name")
        form.addWidget(self.f_name)

        form.addWidget(_lbl("Customer Type"))
        self.f_type = QComboBox()
        self.f_type.addItems(["Retail", "Wholesale", "Contractor"])
        form.addWidget(self.f_type)

        # ── Contact ──
        form.addWidget(_lbl("CONTACT", "section_label"))
        form.addWidget(_divider())

        row_mob = QHBoxLayout()
        col1 = QVBoxLayout()
        col1.addWidget(_lbl("Mobile"))
        self.f_mobile = QLineEdit()
        self.f_mobile.setPlaceholderText("Primary")
        col1.addWidget(self.f_mobile)

        col2 = QVBoxLayout()
        col2.addWidget(_lbl("WhatsApp"))
        self.f_whatsapp = QLineEdit()
        self.f_whatsapp.setPlaceholderText("WhatsApp No.")
        col2.addWidget(self.f_whatsapp)

        row_mob.addLayout(col1)
        row_mob.addLayout(col2)
        form.addLayout(row_mob)

        form.addWidget(_lbl("Alternate Mobile"))
        self.f_alt_mobile = QLineEdit()
        self.f_alt_mobile.setPlaceholderText("Optional")
        form.addWidget(self.f_alt_mobile)

        form.addWidget(_lbl("Email"))
        self.f_email = QLineEdit()
        self.f_email.setPlaceholderText("email@example.com")
        form.addWidget(self.f_email)

        form.addWidget(_lbl("GST Number"))
        self.f_gst = QLineEdit()
        self.f_gst.setPlaceholderText("27XXXXX0000X1ZX")
        form.addWidget(self.f_gst)

        # ── Address ──
        form.addWidget(_lbl("ADDRESS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Address"))
        self.f_address = QLineEdit()
        self.f_address.setPlaceholderText("Street / Area")
        form.addWidget(self.f_address)

        row_city = QHBoxLayout()
        col_city = QVBoxLayout()
        col_city.addWidget(_lbl("City"))
        self.f_city = QLineEdit()
        self.f_city.setPlaceholderText("City")
        col_city.addWidget(self.f_city)

        col_pin = QVBoxLayout()
        col_pin.addWidget(_lbl("Pincode"))
        self.f_pincode = QLineEdit()
        self.f_pincode.setPlaceholderText("411001")
        col_pin.addWidget(self.f_pincode)

        row_city.addLayout(col_city)
        row_city.addLayout(col_pin)
        form.addLayout(row_city)

        # ── Credit ──
        form.addWidget(_lbl("CREDIT", "section_label"))
        form.addWidget(_divider())

        row_credit = QHBoxLayout()
        col_cl = QVBoxLayout()
        col_cl.addWidget(_lbl("Credit Limit (₹)"))
        self.f_credit_limit = QLineEdit()
        self.f_credit_limit.setPlaceholderText("0.00")
        col_cl.addWidget(self.f_credit_limit)

        col_ob = QVBoxLayout()
        col_ob.addWidget(_lbl("Outstanding (₹)"))
        self.f_outstanding = QLineEdit()
        self.f_outstanding.setPlaceholderText("0.00")
        col_ob.addWidget(self.f_outstanding)

        row_credit.addLayout(col_cl)
        row_credit.addLayout(col_ob)
        form.addLayout(row_credit)

        # ── Status & Notes ──
        form.addWidget(_lbl("OTHER", "section_label"))
        form.addWidget(_divider())

        self.f_active = QCheckBox("  Active Customer")
        self.f_active.setChecked(True)
        form.addWidget(self.f_active)

        form.addWidget(_lbl("Notes (optional)"))
        self.f_notes = QTextEdit()
        self.f_notes.setFixedHeight(60)
        self.f_notes.setPlaceholderText("Any remarks…")
        form.addWidget(self.f_notes)

        form.addStretch()
        scroll.setWidget(form_widget)

        # ── Buttons ──
        btn_bar = QWidget()
        btn_layout = QVBoxLayout(btn_bar)
        btn_layout.setContentsMargins(14, 8, 14, 0)
        btn_layout.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Customer")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_customer)

        self.btn_update = QPushButton("✏️  Update Customer")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self.update_customer)

        row_btns = QHBoxLayout()
        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_customer)

        self.btn_clear = QPushButton("↩  Clear")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        row_btns.addWidget(self.btn_delete)
        row_btns.addWidget(self.btn_clear)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_update)
        btn_layout.addLayout(row_btns)

        outer_layout.addWidget(scroll)
        outer_layout.addWidget(btn_bar)
        return outer

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search by name, mobile, city, GST, type…")
        self.search_input.textChanged.connect(self._on_search)
        layout.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self.select_customer)

        hh = self.table.horizontalHeader()
        for i, (_, width) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, width)
        hh.setStretchLastSection(True)

        layout.addWidget(self.table)
        return panel

    # ── SEARCH DEBOUNCE ───────────────────────────────────────────────────────

    def _on_search(self):
        if not hasattr(self, "_search_timer"):
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_customers)
        self._search_timer.start(250)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _credit_val(self, widget: QLineEdit) -> float:
        try:
            return float(widget.text().strip() or "0")
        except ValueError:
            return 0.0

    def save_customer(self):
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Customer name is required!")
            self.f_name.setFocus()
            return
        try:
            self.service.add_customer(
                name                = self.f_name.text(),
                customer_type       = self.f_type.currentText(),
                mobile              = self.f_mobile.text(),
                whatsapp            = self.f_whatsapp.text(),
                alternate_mobile    = self.f_alt_mobile.text(),
                email               = self.f_email.text(),
                gst_number          = self.f_gst.text(),
                address             = self.f_address.text(),
                city                = self.f_city.text(),
                pincode             = self.f_pincode.text(),
                credit_limit        = self._credit_val(self.f_credit_limit),
                outstanding_balance = self._credit_val(self.f_outstanding),
                is_active           = self.f_active.isChecked(),
                notes               = self.f_notes.toPlainText(),
            )
            QMessageBox.information(self, "Saved", "✅ Customer saved successfully!")
            self.clear_form()
            self.load_customers()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_customer(self):
        if not self.selected_customer_id:
            QMessageBox.warning(self, "Warning", "Select a customer from the table first.")
            return
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Customer name is required!")
            return
        try:
            self.service.update_customer(
                customer_id         = self.selected_customer_id,
                name                = self.f_name.text(),
                customer_type       = self.f_type.currentText(),
                mobile              = self.f_mobile.text(),
                whatsapp            = self.f_whatsapp.text(),
                alternate_mobile    = self.f_alt_mobile.text(),
                email               = self.f_email.text(),
                gst_number          = self.f_gst.text(),
                address             = self.f_address.text(),
                city                = self.f_city.text(),
                pincode             = self.f_pincode.text(),
                credit_limit        = self._credit_val(self.f_credit_limit),
                outstanding_balance = self._credit_val(self.f_outstanding),
                is_active           = self.f_active.isChecked(),
                notes               = self.f_notes.toPlainText(),
            )
            QMessageBox.information(self, "Updated", "✅ Customer updated successfully!")
            self.clear_form()
            self.load_customers()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_customer(self):
        if not self.selected_customer_id:
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this customer permanently?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_customer(self.selected_customer_id)
                QMessageBox.information(self, "Deleted", "✅ Customer deleted.")
                self.clear_form()
                self.load_customers()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # ── LOAD TABLE ────────────────────────────────────────────────────────────

    def load_customers(self):
        try:
            keyword      = self.search_input.text().strip()
            active_only  = self.chk_active_only.isChecked()
            customers = (
                self.service.search_customers(keyword, active_only=active_only)
                if keyword else
                self.service.get_all_customers(active_only=active_only)
            )

            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(customers))

            TYPE_BG = {
                "Retail":     QColor("#1e3a5f"),
                "Wholesale":  QColor("#1a3d2b"),
                "Contractor": QColor("#3d2a0a"),
            }

            for row, c in enumerate(customers):
                created = c.created_at.strftime("%d-%m-%Y") if c.created_at else ""
                values = [
                    str(c.customer_id),
                    c.name or "",
                    c.customer_type or "Retail",
                    c.mobile or "",
                    c.whatsapp or "",
                    c.email or "",
                    c.city or "",
                    c.gst_number or "",
                    f"₹{float(c.credit_limit or 0):,.0f}",
                    f"₹{float(c.outstanding_balance or 0):,.0f}",
                    "✅ Active" if c.is_active else "⛔ Inactive",
                    created,
                ]
                row_bg = TYPE_BG.get(c.customer_type or "Retail")
                for col, val in enumerate(values):
                    item = QTableWidgetItem(val)
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                    if row_bg:
                        item.setBackground(row_bg)
                    # dim inactive rows
                    if not c.is_active:
                        item.setForeground(QColor(TEXT_SUB))
                    self.table.setItem(row, col, item)
                self.table.setRowHeight(row, 34)

            self.table.setSortingEnabled(True)
            n = len(customers)
            self.record_count.setText(f"{n} customer{'s' if n != 1 else ''}")

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    # ── SELECT ROW ────────────────────────────────────────────────────────────

    def select_customer(self, row: int, _col: int):
        try:
            cid = int(self.table.item(row, 0).text())
            self.selected_customer_id = cid
            c = self.service.get_customer_by_id(cid)
            if not c:
                return

            self.f_name.setText(c.name or "")
            idx = self.f_type.findText(c.customer_type or "Retail")
            self.f_type.setCurrentIndex(idx if idx >= 0 else 0)
            self.f_mobile.setText(c.mobile or "")
            self.f_whatsapp.setText(c.whatsapp or "")
            self.f_alt_mobile.setText(c.alternate_mobile or "")
            self.f_email.setText(c.email or "")
            self.f_gst.setText(c.gst_number or "")
            self.f_address.setText(c.address or "")
            self.f_city.setText(c.city or "")
            self.f_pincode.setText(c.pincode or "")
            self.f_credit_limit.setText(str(c.credit_limit or "0"))
            self.f_outstanding.setText(str(c.outstanding_balance or "0"))
            self.f_active.setChecked(bool(c.is_active))
            self.f_notes.setPlainText(c.notes or "")

            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(True)
            self.btn_delete.setEnabled(True)
            self.btn_print.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── CLEAR ─────────────────────────────────────────────────────────────────

    def clear_form(self):
        self.selected_customer_id = None
        for w in (self.f_name, self.f_mobile, self.f_whatsapp, self.f_alt_mobile,
                  self.f_email, self.f_gst, self.f_address,
                  self.f_city, self.f_pincode,
                  self.f_credit_limit, self.f_outstanding):
            w.clear()
        self.f_notes.clear()
        self.f_type.setCurrentIndex(0)
        self.f_active.setChecked(True)
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.btn_print.setEnabled(False)
        self.f_name.setFocus()

    # ── EXPORT CSV ────────────────────────────────────────────────────────────

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Customers", "customers_export.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            rows = self.service.get_customers_as_dicts()
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            QMessageBox.information(self, "Exported", f"✅ Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    # ── PRINT CARD ────────────────────────────────────────────────────────────

    def print_customer_card(self):

        if not self.selected_customer_id:
            return
    
        c = self.service.get_customer_by_id(
            self.selected_customer_id
        )
    
        if not c:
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
        ACCENT     = colors.HexColor("#2563EB")
        TEXT_WHITE = colors.HexColor("#F1F5F9")
        TEXT_LIGHT = colors.HexColor("#94A3B8")
        BORDER     = colors.HexColor("#334155")
        SUCCESS    = colors.HexColor("#22C55E")
        DANGER     = colors.HexColor("#EF4444")
    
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
        money_style = ParagraphStyle(
            "money", fontSize=13, textColor=SUCCESS,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        outstanding_style = ParagraphStyle(
            "outstanding", fontSize=13,
            textColor=DANGER if float(c.outstanding_balance or 0) > 0 else SUCCESS,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        status_style = ParagraphStyle(
            "status", fontSize=10,
            textColor=SUCCESS if c.is_active else DANGER,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        footer_style = ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        )
    
        filename = f"Customer_{c.customer_id}.pdf"
    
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
            Paragraph("CUSTOMER CARD", title_style),
        ]
    
        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ]))
    
        elements.append(header_tbl)
        elements.append(Spacer(1, 4 * mm))
    
        address_text = f"{c.address or '-'}, {c.city or ''} {c.pincode or ''}".strip()
    
        rows = [
            [Paragraph("Name", label_style),
             Paragraph(str(c.name or "—"), value_style)],
            [Paragraph("Customer Type", label_style),
             Paragraph(str(c.customer_type or "Retail"), value_style)],
            [Paragraph("Mobile", label_style),
             Paragraph(str(c.mobile or "—"), value_style)],
            [Paragraph("WhatsApp", label_style),
             Paragraph(str(c.whatsapp or "—"), value_style)],
            [Paragraph("Alternate Mobile", label_style),
             Paragraph(str(c.alternate_mobile or "—"), value_style)],
            [Paragraph("Email", label_style),
             Paragraph(str(c.email or "—"), value_style)],
            [Paragraph("GST Number", label_style),
             Paragraph(str(c.gst_number or "—"), value_style)],
            [Paragraph("Address", label_style),
             Paragraph(address_text, value_style)],
            [Paragraph("Notes", label_style),
             Paragraph(str(c.notes or "—"), value_style)],
        ]
    
        details_tbl = Table(rows, colWidths=[CW * 0.35, CW * 0.65])
        details_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
            ("LINEBELOW",     (0, 0), (-1, -2), 0.3, BORDER),
            ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ]))
    
        elements.append(details_tbl)
        elements.append(Spacer(1, 4 * mm))
    
        summary_tbl = Table(
            [
                [Paragraph("CREDIT LIMIT", title_style),
                 Paragraph(f"₹{float(c.credit_limit or 0):,.2f}", money_style)],
                [Paragraph("OUTSTANDING", title_style),
                 Paragraph(f"₹{float(c.outstanding_balance or 0):,.2f}", outstanding_style)],
                [Paragraph("STATUS", title_style),
                 Paragraph("Active" if c.is_active else "Inactive", status_style)],
            ],
            colWidths=[CW * 0.4, CW * 0.6],
        )
        summary_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("LINEABOVE",     (0, 0), (-1, 0), 0.5, ACCENT),
            ("LINEBELOW",     (0, 0), (-1, 0), 0.3, BORDER),
            ("LINEBELOW",     (0, 1), (-1, 1), 0.3, BORDER),
            ("TOPPADDING",    (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))
    
        elements.append(summary_tbl)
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