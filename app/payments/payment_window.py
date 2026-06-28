from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QLineEdit, QPushButton, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QSplitter,
    QScrollArea, QAbstractItemView,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.payments.payment_service import PaymentService

# ── Colour tokens ─────────────────────────────────────────────────────────────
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

PARTY_TYPES    = ["Customer", "Supplier"]
REF_TYPES      = ["Sale", "Purchase", "Other"]
PAYMENT_MODES  = ["Cash", "UPI", "Bank Transfer", "Cheque", "Card", "Credit"]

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
QLabel#payment_no_label {{
    font-size: 14px;
    font-weight: bold;
    color: {TEXT_ACCENT};
    padding: 4px 0;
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
QLabel#balance_label {{
    font-size: 16px;
    font-weight: bold;
    padding: 4px 0;
}}
QLineEdit, QComboBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QComboBox:focus {{
    border: 1px solid {PRIMARY};
}}
QLineEdit:read-only {{
    background-color: #0d1424;
    color: {TEXT_SUB};
}}
QComboBox::drop-down {{ border: none; padding-right: 8px; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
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
QPushButton:disabled {{ opacity: 0.4; }}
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
    background: {SURFACE};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{ height: 0px; }}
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


class PaymentWindow(QWidget):

    COLUMNS = [
        ("Pay No",      100),
        ("Party Type",   90),
        ("Party Name",  150),
        ("Ref Type",     80),
        ("Ref No",      110),
        ("Mode",         90),
        ("Total ₹",     110),
        ("Paid ₹",      110),
        ("Balance ₹",   110),
        ("Date",        130),
    ]

    def __init__(self):
        super().__init__()
        self.service = PaymentService()
        self.selected_id: int | None = None
        self._search_timer: QTimer | None = None

        self.setWindowTitle("Payment Management — Pawar Hardware ERP")
        self.resize(1300, 740)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("💰  Payment Management")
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
        splitter.setSizes([340, 960])
        root.addWidget(splitter)

        self.load_payments()

    # ── FORM PANEL ────────────────────────────────────────────────────────────

    def _build_form_panel(self) -> QWidget:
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

        # Payment No
        self.payment_no_label = QLabel("Payment No: —")
        self.payment_no_label.setObjectName("payment_no_label")
        form.addWidget(self.payment_no_label)
        form.addWidget(_divider())

        # Party
        form.addWidget(_lbl("PARTY DETAILS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Party Type"))
        self.f_party_type = QComboBox()
        self.f_party_type.addItems(PARTY_TYPES)
        form.addWidget(self.f_party_type)

        form.addWidget(_lbl("Party Name *"))
        self.f_party_name = QLineEdit()
        self.f_party_name.setPlaceholderText("Customer or Supplier name")
        form.addWidget(self.f_party_name)

        # Reference
        form.addWidget(_lbl("REFERENCE", "section_label"))
        form.addWidget(_divider())

        row_ref = QHBoxLayout()

        col_rtype = QVBoxLayout()
        col_rtype.addWidget(_lbl("Reference Type"))
        self.f_ref_type = QComboBox()
        self.f_ref_type.addItems(REF_TYPES)
        col_rtype.addWidget(self.f_ref_type)

        col_rno = QVBoxLayout()
        col_rno.addWidget(_lbl("Reference No"))
        self.f_ref_no = QLineEdit()
        self.f_ref_no.setPlaceholderText("e.g. INV-0001")
        col_rno.addWidget(self.f_ref_no)

        row_ref.addLayout(col_rtype)
        row_ref.addLayout(col_rno)
        form.addLayout(row_ref)

        # Payment
        form.addWidget(_lbl("PAYMENT", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Payment Mode"))
        self.f_mode = QComboBox()
        self.f_mode.addItems(PAYMENT_MODES)
        form.addWidget(self.f_mode)

        row_amounts = QHBoxLayout()

        col_total = QVBoxLayout()
        col_total.addWidget(_lbl("Total Amount ₹ *"))
        self.f_total = QLineEdit()
        self.f_total.setPlaceholderText("0.00")
        self.f_total.textChanged.connect(self._update_balance)
        col_total.addWidget(self.f_total)

        col_paid = QVBoxLayout()
        col_paid.addWidget(_lbl("Paid Amount ₹ *"))
        self.f_paid = QLineEdit()
        self.f_paid.setPlaceholderText("0.00")
        self.f_paid.textChanged.connect(self._update_balance)
        col_paid.addWidget(self.f_paid)

        row_amounts.addLayout(col_total)
        row_amounts.addLayout(col_paid)
        form.addLayout(row_amounts)

        self.balance_label = QLabel("Balance: ₹ 0.00")
        self.balance_label.setObjectName("balance_label")
        self.balance_label.setStyleSheet(f"color: {WARNING}; font-size: 15px; font-weight: bold;")
        form.addWidget(self.balance_label)

        form.addWidget(_lbl("Remarks"))
        self.f_remarks = QLineEdit()
        self.f_remarks.setPlaceholderText("Optional notes")
        form.addWidget(self.f_remarks)

        form.addStretch()
        scroll.setWidget(form_widget)

        # Buttons
        btn_bar = QWidget()
        btn_layout = QVBoxLayout(btn_bar)
        btn_layout.setContentsMargins(14, 8, 14, 0)
        btn_layout.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Payment")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_payment)

        self.btn_update = QPushButton("✏️  Update Payment")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self.update_payment)

        row_btns = QHBoxLayout()

        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_payment)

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

    # ── TABLE PANEL ───────────────────────────────────────────────────────────

    def _build_table_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search by party name, payment no, reference…")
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
        for i, (_, width) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, width)

        layout.addWidget(self.table)

        self.summary_label = QLabel("")
        self.summary_label.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px; padding: 4px 0;")
        layout.addWidget(self.summary_label)

        return panel

    # ── HELPERS ───────────────────────────────────────────────────────────────

    def _update_balance(self):
        try:
            total   = float(self.f_total.text() or 0)
            paid    = float(self.f_paid.text() or 0)
            balance = round(total - paid, 2)
            self.balance_label.setText(f"Balance: ₹ {balance:,.2f}")
            color = DANGER if balance > 0 else SUCCESS
            self.balance_label.setStyleSheet(
                f"color: {color}; font-size: 15px; font-weight: bold;"
            )
        except Exception:
            self.balance_label.setText("Balance: ₹ 0.00")

    def _refresh_payment_no(self):
        self.payment_no_label.setText(
            f"Payment No: {self.service.generate_payment_no()}"
        )

    # ── LOAD ──────────────────────────────────────────────────────────────────

    def load_payments(self):
        try:
            keyword  = self.search_input.text().strip() if hasattr(self, "search_input") else ""
            payments = (
                self.service.search_payments(keyword)
                if keyword
                else self.service.get_all_payments()
            )
            self._populate_table(payments)
            self._refresh_payment_no()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_table(self, payments: list):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(payments))

        total_paid    = 0.0
        total_pending = 0.0

        for row, p in enumerate(payments):
            paid    = float(p.paid_amount or 0)
            balance = float(p.balance_amount or 0)
            total_paid    += paid
            total_pending += balance

            date_str = (
                p.payment_date.strftime("%d-%m-%Y  %H:%M")
                if p.payment_date else ""
            )
            values = [
                p.payment_no or "",
                p.party_type or "",
                p.party_name or "",
                p.reference_type or "",
                p.reference_no or "",
                p.payment_mode or "",
                f"₹{float(p.total_amount or 0):,.2f}",
                f"₹{paid:,.2f}",
                f"₹{balance:,.2f}",
                date_str,
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 7:
                    item.setForeground(QColor(SUCCESS))
                if col == 8 and balance > 0:
                    item.setForeground(QColor(DANGER))
                elif col == 8 and balance == 0:
                    item.setForeground(QColor(SUCCESS))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        count = len(payments)
        self.record_count.setText(f"{count} payment{'s' if count != 1 else ''}")
        self.summary_label.setText(
            f"  {count} records   |   "
            f"Collected: ₹{total_paid:,.2f}   |   "
            f"Pending: ₹{total_pending:,.2f}"
        )

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_payments)
        self._search_timer.start(250)

    # ── SELECT ROW ────────────────────────────────────────────────────────────

    def _on_row_click(self, row: int, _col: int):
        try:
            pay_no_item = self.table.item(row, 0)
            if not pay_no_item:
                return

            pay_no = pay_no_item.text()
            payments = self.service.search_payments(pay_no)
            if not payments:
                return

            p = payments[0]
            self.selected_id = p.payment_id

            idx = self.f_party_type.findText(p.party_type or "")
            if idx >= 0:
                self.f_party_type.setCurrentIndex(idx)

            self.f_party_name.setText(p.party_name or "")

            idx = self.f_ref_type.findText(p.reference_type or "")
            if idx >= 0:
                self.f_ref_type.setCurrentIndex(idx)

            self.f_ref_no.setText(p.reference_no or "")

            idx = self.f_mode.findText(p.payment_mode or "")
            if idx >= 0:
                self.f_mode.setCurrentIndex(idx)

            self.f_total.setText(str(p.total_amount or "0"))
            self.f_paid.setText(str(p.paid_amount or "0"))
            self.f_remarks.setText(p.remarks or "")

            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(True)
            self.btn_delete.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _get_form_data(self) -> dict:
        return {
            "party_type":     self.f_party_type.currentText(),
            "party_name":     self.f_party_name.text().strip(),
            "reference_type": self.f_ref_type.currentText(),
            "reference_no":   self.f_ref_no.text().strip(),
            "payment_mode":   self.f_mode.currentText(),
            "total_amount":   float(self.f_total.text() or 0),
            "paid_amount":    float(self.f_paid.text() or 0),
            "remarks":        self.f_remarks.text().strip(),
        }

    def save_payment(self):
        if not self.f_party_name.text().strip():
            QMessageBox.warning(self, "Validation", "Party name is required!")
            self.f_party_name.setFocus()
            return
        try:
            float(self.f_total.text() or 0)
            float(self.f_paid.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "Validation", "Amount must be a valid number!")
            return
        try:
            pay_no = self.service.add_payment(**self._get_form_data())
            QMessageBox.information(self, "Saved", f"✅ Payment saved!\nPayment No: {pay_no}")
            self.clear_form()
            self.load_payments()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_payment(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Warning", "Select a payment from the table first.")
            return
        try:
            self.service.update_payment(payment_id=self.selected_id, **self._get_form_data())
            QMessageBox.information(self, "Updated", "✅ Payment updated successfully!")
            self.clear_form()
            self.load_payments()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_payment(self):
        if not self.selected_id:
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this payment permanently?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_payment(self.selected_id)
                QMessageBox.information(self, "Deleted", "✅ Payment deleted.")
                self.clear_form()
                self.load_payments()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def clear_form(self):
        self.selected_id = None
        self.f_party_type.setCurrentIndex(0)
        self.f_party_name.clear()
        self.f_ref_type.setCurrentIndex(0)
        self.f_ref_no.clear()
        self.f_mode.setCurrentIndex(0)
        self.f_total.clear()
        self.f_paid.clear()
        self.f_remarks.clear()
        self.balance_label.setText("Balance: ₹ 0.00")
        self.balance_label.setStyleSheet(
            f"color: {WARNING}; font-size: 15px; font-weight: bold;"
        )
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self._refresh_payment_no()
        self.f_party_name.setFocus()