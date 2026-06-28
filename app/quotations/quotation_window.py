from __future__ import annotations

import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QSplitter, QScrollArea,
    QAbstractItemView, QDoubleSpinBox, QSpinBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.quotations.quotation_service import QuotationService
from app.printing.quotation_print import QuotationPrint

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
TEXT_ACCENT   = "#38BDF8"
SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"
ORANGE        = "#F97316"

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QLabel#page_title {{
    font-size: 17px; font-weight: bold; color: {TEXT_MAIN};
}}
QLabel#qt_no_label {{
    font-size: 14px; font-weight: bold; color: {TEXT_ACCENT}; padding: 4px 0;
}}
QLabel#section_label {{
    font-size: 10px; font-weight: bold; color: {TEXT_SUB};
    letter-spacing: 2px; padding-top: 8px;
}}
QLabel#field_label {{
    font-size: 12px; color: {TEXT_SUB}; padding-top: 4px;
}}
QLabel#total_label {{
    font-size: 18px; font-weight: bold; color: {ORANGE}; padding: 6px 0;
}}
QLineEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {PRIMARY};
}}
QLineEdit:read-only {{
    background-color: #0d1424; color: {TEXT_SUB};
}}
QPushButton {{
    border-radius: 6px; padding: 9px 18px;
    font-size: 13px; font-weight: 500;
}}
QPushButton#btn_save {{
    background-color: {PRIMARY}; color: white; border: none;
}}
QPushButton#btn_save:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_print {{
    background-color: {ORANGE}; color: white; border: none;
}}
QPushButton#btn_print:hover {{ background-color: #ea6c10; }}
QPushButton#btn_whatsapp {{
    background-color: #075e54; color: white; border: none;
}}
QPushButton#btn_whatsapp:hover {{ background-color: #064d44; }}
QPushButton#btn_convert {{
    background-color: #0d7a3e; color: white; border: none;
}}
QPushButton#btn_convert:hover {{ background-color: #0a6232; }}
QPushButton#btn_delete {{
    background-color: #7f1d1d; color: #fca5a5; border: 1px solid {DANGER};
}}
QPushButton#btn_delete:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_clear {{
    background-color: transparent; color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_clear:hover {{ background-color: {SURFACE_LIGHT}; color: {TEXT_MAIN}; }}
QPushButton:disabled {{ opacity: 0.4; }}
QLineEdit#search_bar {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px; padding: 8px 12px;
}}
QLineEdit#search_bar:focus {{ border: 1px solid {PRIMARY}; }}
QTableWidget {{
    background-color: {SURFACE}; color: {TEXT_MAIN};
    border: none; gridline-color: {SURFACE_LIGHT};
    font-size: 12px; alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{ padding: 6px 10px; border: none; }}
QTableWidget::item:selected {{ background-color: {PRIMARY}; color: white; }}
QHeaderView::section {{
    background-color: {SURFACE_MID}; color: {TEXT_SUB};
    font-size: 10px; font-weight: bold; letter-spacing: 1px;
    padding: 8px 10px; border: none;
    border-bottom: 1px solid {SURFACE_LIGHT};
}}
QSplitter::handle {{ background-color: {SURFACE_LIGHT}; width: 2px; }}
QScrollBar:vertical {{ background: {SURFACE}; width: 6px; border-radius: 3px; }}
QScrollBar::handle:vertical {{ background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _lbl(text: str, kind: str = "field_label") -> QLabel:
    l = QLabel(text)
    l.setObjectName(kind)
    return l


def _divider() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.HLine)
    line.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return line


class QuotationWindow(QWidget):

    COLUMNS = [
        ("Qt No",      100),
        ("Customer",   150),
        ("Mobile",     110),
        ("Product",    160),
        ("Qty",         55),
        ("Rate ₹",      90),
        ("GST %",       60),
        ("Total ₹",    120),
        ("Status",      90),
        ("Date",       130),
    ]

    def __init__(self):
        super().__init__()
        self.service = QuotationService()
        self._search_timer: QTimer | None = None

        self.setWindowTitle("Quotations — Pawar Hardware ERP")
        self.resize(1300, 740)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("📄  Quotations")
        title.setObjectName("page_title")
        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        root.addLayout(header)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form_panel())
        splitter.addWidget(self._build_table_panel())
        splitter.setSizes([360, 940])
        root.addWidget(splitter)

        self.load_quotations()

    # ── FORM ──────────────────────────────────────────────────────────────────

    def _build_form_panel(self) -> QWidget:
        outer = QWidget()
        ol = QVBoxLayout(outer)
        ol.setContentsMargins(0, 0, 0, 0)
        ol.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        fw = QWidget()
        form = QVBoxLayout(fw)
        form.setContentsMargins(14, 14, 14, 14)
        form.setSpacing(4)

        self.qt_no_label = QLabel("Quotation No: —")
        self.qt_no_label.setObjectName("qt_no_label")
        form.addWidget(self.qt_no_label)
        form.addWidget(_divider())

        form.addWidget(_lbl("CUSTOMER", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Customer Name *"))
        self.f_customer = QLineEdit()
        self.f_customer.setPlaceholderText("e.g. Ramesh Patil")
        form.addWidget(self.f_customer)

        row_contact = QHBoxLayout()
        col_mob = QVBoxLayout()
        col_mob.addWidget(_lbl("Mobile *"))
        self.f_mobile = QLineEdit()
        self.f_mobile.setPlaceholderText("10-digit")
        col_mob.addWidget(self.f_mobile)

        col_email = QVBoxLayout()
        col_email.addWidget(_lbl("Email"))
        self.f_email = QLineEdit()
        self.f_email.setPlaceholderText("Optional")
        col_email.addWidget(self.f_email)

        row_contact.addLayout(col_mob)
        row_contact.addLayout(col_email)
        form.addLayout(row_contact)

        form.addWidget(_lbl("PRODUCT", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Product Name *"))
        self.f_product = QLineEdit()
        self.f_product.setPlaceholderText("e.g. Anchor 6A Switch")
        form.addWidget(self.f_product)

        row_nums = QHBoxLayout()

        col_qty = QVBoxLayout()
        col_qty.addWidget(_lbl("Quantity *"))
        self.f_qty = QSpinBox()
        self.f_qty.setRange(1, 99999)
        self.f_qty.setValue(1)
        self.f_qty.valueChanged.connect(self._calc)
        col_qty.addWidget(self.f_qty)

        col_rate = QVBoxLayout()
        col_rate.addWidget(_lbl("Rate ₹ *"))
        self.f_rate = QDoubleSpinBox()
        self.f_rate.setRange(0, 9_999_999)
        self.f_rate.setDecimals(2)
        self.f_rate.setGroupSeparatorShown(True)
        self.f_rate.valueChanged.connect(self._calc)
        col_rate.addWidget(self.f_rate)

        col_gst = QVBoxLayout()
        col_gst.addWidget(_lbl("GST %"))
        self.f_gst = QDoubleSpinBox()
        self.f_gst.setRange(0, 28)
        self.f_gst.setDecimals(0)
        self.f_gst.setValue(18)
        self.f_gst.valueChanged.connect(self._calc)
        col_gst.addWidget(self.f_gst)

        row_nums.addLayout(col_qty)
        row_nums.addLayout(col_rate)
        row_nums.addLayout(col_gst)
        form.addLayout(row_nums)

        form.addWidget(_lbl("TOTALS", "section_label"))
        form.addWidget(_divider())

        row_tot = QHBoxLayout()
        col_sub = QVBoxLayout()
        col_sub.addWidget(_lbl("Subtotal ₹"))
        self.f_subtotal = QLineEdit()
        self.f_subtotal.setReadOnly(True)
        col_sub.addWidget(self.f_subtotal)

        col_gst_amt = QVBoxLayout()
        col_gst_amt.addWidget(_lbl("GST Amount ₹"))
        self.f_gst_amount = QLineEdit()
        self.f_gst_amount.setReadOnly(True)
        col_gst_amt.addWidget(self.f_gst_amount)

        row_tot.addLayout(col_sub)
        row_tot.addLayout(col_gst_amt)
        form.addLayout(row_tot)

        self.f_total_label = QLabel("₹ 0.00")
        self.f_total_label.setObjectName("total_label")
        form.addWidget(self.f_total_label)

        form.addWidget(_lbl("Notes (optional)", "section_label"))
        self.f_notes = QLineEdit()
        self.f_notes.setPlaceholderText("Terms, delivery notes…")
        form.addWidget(self.f_notes)

        form.addStretch()
        scroll.setWidget(fw)

        # Buttons
        btn_bar = QWidget()
        bl = QVBoxLayout(btn_bar)
        bl.setContentsMargins(14, 8, 14, 0)
        bl.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Quotation")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_quotation)

        row1 = QHBoxLayout()
        self.btn_print = QPushButton("🖨  Print")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_quotation)

        self.btn_whatsapp = QPushButton("📲  WhatsApp")
        self.btn_whatsapp.setObjectName("btn_whatsapp")
        self.btn_whatsapp.setEnabled(False)
        self.btn_whatsapp.clicked.connect(self.send_whatsapp)

        row1.addWidget(self.btn_print)
        row1.addWidget(self.btn_whatsapp)

        row2 = QHBoxLayout()
        self.btn_convert = QPushButton("✅  Convert to Sale")
        self.btn_convert.setObjectName("btn_convert")
        self.btn_convert.setEnabled(False)
        self.btn_convert.clicked.connect(self.convert_to_sale)

        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_quotation)

        row2.addWidget(self.btn_convert)
        row2.addWidget(self.btn_delete)

        self.btn_clear = QPushButton("↩  Clear Form")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        bl.addWidget(self.btn_save)
        bl.addLayout(row1)
        bl.addLayout(row2)
        bl.addWidget(self.btn_clear)

        ol.addWidget(scroll)
        ol.addWidget(btn_bar)
        return outer

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search customer, product, quotation no…")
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
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self._on_row_click)

        hh = self.table.horizontalHeader()
        for i, (_, w) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, w)

        layout.addWidget(self.table)
        return panel

    # ── LOGIC ─────────────────────────────────────────────────────────────────

    def _calc(self):
        try:
            qty  = self.f_qty.value()
            rate = self.f_rate.value()
            gst  = self.f_gst.value()
            sub  = round(qty * rate, 2)
            ga   = round(sub * gst / 100, 2)
            tot  = round(sub + ga, 2)
            self.f_subtotal.setText(f"{sub:,.2f}")
            self.f_gst_amount.setText(f"{ga:,.2f}")
            self.f_total_label.setText(f"₹ {tot:,.2f}")
        except Exception:
            pass

    def _refresh_qt_no(self):
        self.qt_no_label.setText(
            f"Quotation No: {self.service.generate_quotation_no()}"
        )

    def _selected_qt_no(self) -> str | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.text() if item else None

    def _set_action_buttons(self, enabled: bool):
        self.btn_print.setEnabled(enabled)
        self.btn_whatsapp.setEnabled(enabled)
        self.btn_convert.setEnabled(enabled)
        self.btn_delete.setEnabled(enabled)

    # ── LOAD ──────────────────────────────────────────────────────────────────

    def load_quotations(self):
        try:
            kw = self.search_input.text().strip() if hasattr(self, "search_input") else ""
            items = (
                self.service.search_quotations(kw)
                if kw
                else self.service.get_all_quotations()
            )
            self._populate_table(items)
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_table(self, items: list):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(items))

        STATUS_COLORS = {
            "Draft":     TEXT_ACCENT,
            "Converted": SUCCESS,
            "Cancelled": DANGER,
        }

        for row, q in enumerate(items):
            date_str = (
                q.quotation_date.strftime("%d-%m-%Y")
                if q.quotation_date else ""
            )
            values = [
                q.quotation_no or "",
                q.customer_name or "",
                q.mobile or "",
                q.product_name or "",
                str(q.quantity or 0),
                f"₹{float(q.rate or 0):,.2f}",
                f"{float(q.gst_percent or 0):.0f}%",
                f"₹{float(q.total_amount or 0):,.2f}",
                q.status or "Draft",
                date_str,
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 7:
                    item.setForeground(QColor(ORANGE))
                if col == 8:
                    item.setForeground(QColor(STATUS_COLORS.get(q.status or "Draft", TEXT_ACCENT)))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        count = len(items)
        self.record_count.setText(f"{count} quotation{'s' if count != 1 else ''}")

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_quotations)
        self._search_timer.start(250)

    def _on_row_click(self, row: int, _col: int):
        self._set_action_buttons(True)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save_quotation(self):
        if not self.f_customer.text().strip():
            QMessageBox.warning(self, "Validation", "Customer name is required!")
            return
        if not self.f_product.text().strip():
            QMessageBox.warning(self, "Validation", "Product name is required!")
            return
        try:
            qt_no = self.service.add_quotation(
                customer_name = self.f_customer.text(),
                mobile        = self.f_mobile.text(),
                product_name  = self.f_product.text(),
                quantity      = self.f_qty.value(),
                rate          = self.f_rate.value(),
                gst_percent   = self.f_gst.value(),
                email         = self.f_email.text(),
                notes         = self.f_notes.text(),
            )
            QMessageBox.information(self, "Saved", f"✅ Quotation saved!\n{qt_no}")
            self.clear_form()
            self.load_quotations()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def print_quotation(self):
        qt_no = self._selected_qt_no()
        if not qt_no:
            QMessageBox.warning(self, "Select", "Please select a quotation.")
            return
        try:
            q = self.service.get_quotation_by_no(qt_no)
            filename = QuotationPrint.print_quotation(q)
            QMessageBox.information(self, "Printed", f"✅ Quotation opened in browser:\n{filename}")
        except Exception as e:
            QMessageBox.critical(self, "Print Error", str(e))

    def send_whatsapp(self):
        qt_no = self._selected_qt_no()
        if not qt_no:
            QMessageBox.warning(self, "Select", "Please select a quotation.")
            return
        try:
            q   = self.service.get_quotation_by_no(qt_no)
            url = QuotationPrint.get_whatsapp_url(q)
            webbrowser.open(url)
        except Exception as e:
            QMessageBox.critical(self, "WhatsApp Error", str(e))

    def convert_to_sale(self):
        qt_no = self._selected_qt_no()
        if not qt_no:
            QMessageBox.warning(self, "Select", "Please select a quotation.")
            return
        confirm = QMessageBox.question(
            self, "Confirm Convert",
            f"Convert {qt_no} to a Sale?\nThis will deduct stock.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.convert_to_sale(qt_no)
                QMessageBox.information(self, "Converted", f"✅ {qt_no} converted to Sale.")
                self.load_quotations()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def delete_quotation(self):
        qt_no = self._selected_qt_no()
        if not qt_no:
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete {qt_no} permanently?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_quotation(qt_no)
                self.load_quotations()
                self._set_action_buttons(False)
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def clear_form(self):
        self.f_customer.clear()
        self.f_mobile.clear()
        self.f_email.clear()
        self.f_product.clear()
        self.f_qty.setValue(1)
        self.f_rate.setValue(0)
        self.f_gst.setValue(18)
        self.f_subtotal.clear()
        self.f_gst_amount.clear()
        self.f_notes.clear()
        self.f_total_label.setText("₹ 0.00")
        self._set_action_buttons(False)
        self._refresh_qt_no()
        self.f_customer.setFocus()