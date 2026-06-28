from __future__ import annotations

import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QLineEdit, QPushButton, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QSplitter,
    QScrollArea, QAbstractItemView, QSpinBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.sales.sale_service import SaleService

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

PAYMENT_MODES = ["Cash", "UPI", "Card", "Bank Transfer", "Credit", "Cheque"]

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
QLabel#invoice_label {{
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
QLabel#total_label {{
    font-size: 18px;
    font-weight: bold;
    color: {SUCCESS};
    padding: 6px 0;
}}
QLineEdit, QComboBox, QSpinBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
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
QPushButton#btn_print {{
    background-color: #0d7a3e;
    color: white;
    border: none;
}}
QPushButton#btn_print:hover {{ background-color: #0a6232; }}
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
QSplitter::handle {{ background-color: {SURFACE_LIGHT}; width: 2px; }}
QScrollBar:vertical {{
    background: {SURFACE}; width: 6px; border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px;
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


class SaleWindow(QWidget):

    COLUMNS = [
        ("Invoice No",  120),
        ("Customer",    150),
        ("Product",     160),
        ("Qty",          55),
        ("Rate ₹",       90),
        ("GST %",        60),
        ("Total ₹",     110),
        ("Mode",         80),
        ("Date",        140),
    ]

    def __init__(self):
        super().__init__()
        self.service = SaleService()
        self._all_sales: list = []
        self._selected_sale_id: int | None = None
        self._search_timer: QTimer | None = None

        self.setWindowTitle("Sales / Billing — Pawar Hardware ERP")
        self.resize(1280, 740)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("🧾  Sales / Billing")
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
        splitter.setSizes([370, 910])
        root.addWidget(splitter)

        self._load_customers()
        self._load_products()
        self.load_sales()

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

        self.invoice_label = QLabel("Invoice No: —")
        self.invoice_label.setObjectName("invoice_label")
        form.addWidget(self.invoice_label)
        form.addWidget(_divider())

        form.addWidget(_lbl("SALE DETAILS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Customer *"))
        self.f_customer = QComboBox()
        self.f_customer.setEditable(True)
        form.addWidget(self.f_customer)

        form.addWidget(_lbl("Product *"))
        self.f_product = QComboBox()
        self.f_product.setEditable(True)
        self.f_product.currentTextChanged.connect(self._load_product_details)
        form.addWidget(self.f_product)

        row_info = QHBoxLayout()
        col_hsn = QVBoxLayout()
        col_hsn.addWidget(_lbl("HSN Code"))
        self.f_hsn = QLineEdit()
        self.f_hsn.setReadOnly(True)
        col_hsn.addWidget(self.f_hsn)

        col_gst = QVBoxLayout()
        col_gst.addWidget(_lbl("GST %"))
        self.f_gst = QLineEdit()
        self.f_gst.setReadOnly(True)
        col_gst.addWidget(self.f_gst)

        col_rate = QVBoxLayout()
        col_rate.addWidget(_lbl("Rate ₹"))
        self.f_rate = QLineEdit()
        self.f_rate.setReadOnly(True)
        col_rate.addWidget(self.f_rate)

        row_info.addLayout(col_hsn)
        row_info.addLayout(col_gst)
        row_info.addLayout(col_rate)
        form.addLayout(row_info)

        self.stock_label = QLabel("Stock: —")
        self.stock_label.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        form.addWidget(self.stock_label)

        row_qty = QHBoxLayout()
        col_qty = QVBoxLayout()
        col_qty.addWidget(_lbl("Quantity *"))
        self.f_qty = QSpinBox()
        self.f_qty.setRange(1, 99999)
        self.f_qty.setValue(1)
        self.f_qty.valueChanged.connect(self._calculate_total)
        col_qty.addWidget(self.f_qty)

        col_mode = QVBoxLayout()
        col_mode.addWidget(_lbl("Payment Mode"))
        self.f_mode = QComboBox()
        self.f_mode.addItems(PAYMENT_MODES)
        col_mode.addWidget(self.f_mode)

        row_qty.addLayout(col_qty)
        row_qty.addLayout(col_mode)
        form.addLayout(row_qty)

        form.addWidget(_lbl("TOTALS", "section_label"))
        form.addWidget(_divider())

        row_totals = QHBoxLayout()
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

        row_totals.addLayout(col_sub)
        row_totals.addLayout(col_gst_amt)
        form.addLayout(row_totals)

        self.f_total = QLabel("₹ 0.00")
        self.f_total.setObjectName("total_label")
        form.addWidget(self.f_total)

        form.addStretch()
        scroll.setWidget(form_widget)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_bar = QWidget()
        btn_layout = QVBoxLayout(btn_bar)
        btn_layout.setContentsMargins(14, 8, 14, 0)
        btn_layout.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Sale")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(42)
        self.btn_save.clicked.connect(self.save_sale)

        row1 = QHBoxLayout()
        self.btn_print = QPushButton("🖨  Print Invoice")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_invoice)

        self.btn_delete = QPushButton("🗑  Delete Sale")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_sale)

        row1.addWidget(self.btn_print)
        row1.addWidget(self.btn_delete)

        self.btn_clear = QPushButton("↩  Clear Selection")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addLayout(row1)
        btn_layout.addWidget(self.btn_clear)

        outer_layout.addWidget(scroll)
        outer_layout.addWidget(btn_bar)
        return outer

    # ── TABLE PANEL ───────────────────────────────────────────────────────────

    def _build_table_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search invoice, customer, product…")
        self.search_input.textChanged.connect(self._on_search)

        self.btn_today = QPushButton("📅  Today")
        self.btn_today.setObjectName("btn_clear")
        self.btn_today.setCheckable(True)
        self.btn_today.toggled.connect(lambda _: self.load_sales())

        toolbar.addWidget(self.search_input, stretch=3)
        toolbar.addWidget(self.btn_today)
        layout.addLayout(toolbar)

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
        self.summary_label.setStyleSheet(
            f"color: {TEXT_SUB}; font-size: 12px; padding: 4px 0;")
        layout.addWidget(self.summary_label)

        return panel

    # ── DATA LOADERS ──────────────────────────────────────────────────────────

    def _load_customers(self):
        self.f_customer.clear()
        try:
            for c in self.service.get_all_customers():
                self.f_customer.addItem(c.name)
        except Exception:
            pass

    def _load_products(self):
        self.f_product.blockSignals(True)
        self.f_product.clear()
        try:
            for p in self.service.get_all_products():
                self.f_product.addItem(p.product_name)
        except Exception:
            pass
        self.f_product.blockSignals(False)
        self._refresh_invoice_no()
        self._load_product_details()

    def _refresh_invoice_no(self):
        self.invoice_label.setText(
            f"Invoice No: {self.service.generate_invoice_no()}")

    def _load_product_details(self):
        name = self.f_product.currentText().strip()
        if not name:
            return
        try:
            product = self.service.get_product(name)
            if not product:
                return
            self.f_hsn.setText(str(product.hsn_code or ""))
            self.f_gst.setText(str(product.gst_percent or "0"))
            self.f_rate.setText(str(product.selling_price or "0"))
            stock = int(product.stock_quantity or 0)
            alert = int(getattr(product, "min_stock_alert", 10) or 10)
            if stock <= 0:
                self.stock_label.setText("❌  OUT OF STOCK")
                self.stock_label.setStyleSheet(
                    f"color: {DANGER}; font-size: 12px; font-weight: bold;")
                self.btn_save.setEnabled(False)
            elif stock <= alert:
                self.stock_label.setText(f"⚠️  Low Stock: {stock} left")
                self.stock_label.setStyleSheet(
                    f"color: {WARNING}; font-size: 12px; font-weight: bold;")
                self.btn_save.setEnabled(True)
            else:
                self.stock_label.setText(f"✅  In Stock: {stock}")
                self.stock_label.setStyleSheet(
                    f"color: {SUCCESS}; font-size: 12px;")
                self.btn_save.setEnabled(True)
            self._calculate_total()
        except Exception:
            pass

    def _calculate_total(self):
        try:
            qty  = self.f_qty.value()
            rate = float(self.f_rate.text() or 0)
            gst  = float(self.f_gst.text() or 0)
            sub       = round(qty * rate, 2)
            gst_amt   = round(sub * gst / 100, 2)
            total     = round(sub + gst_amt, 2)
            self.f_subtotal.setText(f"{sub:,.2f}")
            self.f_gst_amount.setText(f"{gst_amt:,.2f}")
            self.f_total.setText(f"₹ {total:,.2f}")
        except Exception:
            pass

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def load_sales(self):
        try:
            keyword = self.search_input.text().strip() if hasattr(self, "search_input") else ""
            if self.btn_today.isChecked():
                sales = self.service.get_today_sales()
            elif keyword:
                sales = self.service.search_sales(keyword)
            else:
                sales = self.service.get_all_sales()
            self._all_sales = sales
            self._populate_table(sales)
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_table(self, sales: list):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(sales))
        total_revenue = 0.0

        for row, s in enumerate(sales):
            total_amount = float(s.total_amount or 0)
            total_revenue += total_amount
            date_str = (
                s.sale_date.strftime("%d-%m-%Y  %H:%M")
                if s.sale_date else ""
            )
            values = [
                s.invoice_no or "",
                s.customer_name or "",
                s.product_name or "",
                str(s.quantity),
                f"₹{float(s.rate or 0):,.2f}",
                f"{float(s.gst_percent or 0):.0f}%",
                f"₹{total_amount:,.2f}",
                s.payment_mode or "Cash",
                date_str,
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 6:
                    item.setForeground(QColor(SUCCESS))
                self.table.setItem(row, col, item)

            # Store sale_id in row for reliable deletion
            self.table.item(row, 0).setData(Qt.UserRole, s.sale_id)
            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        count = len(sales)
        self.record_count.setText(f"{count} sale{'s' if count != 1 else ''}")
        self.summary_label.setText(
            f"  {count} records   |   Total Revenue: ₹{total_revenue:,.2f}")

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_sales)
        self._search_timer.start(250)

    def _on_row_click(self, row: int, _col: int):
        item = self.table.item(row, 0)
        if item:
            self._selected_sale_id = item.data(Qt.UserRole)
            self.btn_print.setEnabled(True)
            self.btn_delete.setEnabled(True)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save_sale(self):
        customer = self.f_customer.currentText().strip()
        product  = self.f_product.currentText().strip()
        qty      = self.f_qty.value()

        if not customer:
            QMessageBox.warning(self, "Validation", "Please select a customer!")
            return
        if not product:
            QMessageBox.warning(self, "Validation", "Please select a product!")
            return
        try:
            invoice_no = self.service.add_sale(
                customer_name = customer,
                product_name  = product,
                quantity      = qty,
                payment_mode  = self.f_mode.currentText(),
            )
            QMessageBox.information(
                self, "Saved", f"✅ Sale saved!\nInvoice: {invoice_no}")
            self.clear_form()
            self._load_products()
            self.load_sales()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_sale(self):
        if not self._selected_sale_id:
            QMessageBox.warning(self, "Select", "Please select a sale row first.")
            return

        row = self.table.currentRow()
        invoice_no = self.table.item(row, 0).text() if row >= 0 else "?"
        customer   = self.table.item(row, 1).text() if row >= 0 else "?"

        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete sale <b>{invoice_no}</b> for <b>{customer}</b>?<br><br>"
            f"Stock will be restored automatically.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_sale(
                    self._selected_sale_id,
                    restore_stock=True
                )
                QMessageBox.information(
                    self, "Deleted",
                    f"✅ Sale {invoice_no} deleted. Stock restored."
                )
                self.clear_form()
                self._load_products()
                self.load_sales()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def print_invoice(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Please select an invoice row first.")
            return
        invoice_item = self.table.item(row, 0)
        if not invoice_item:
            return
        sale = self.service.get_sale_by_invoice(invoice_item.text())
        if not sale:
            QMessageBox.warning(self, "Error", "Invoice not found.")
            return
        try:
            from app.invoices.invoice_pdf import InvoicePDF
            filename = InvoicePDF.generate(sale)
            QMessageBox.information(
                self, "Success", f"✅ Invoice created:\n{filename}")
            if os.path.exists(filename):
                webbrowser.open(f"file:///{os.path.abspath(filename)}")
        except Exception as e:
            QMessageBox.critical(self, "Print Error", str(e))

    def clear_form(self):
        self._selected_sale_id = None
        self.f_qty.setValue(1)
        self.f_subtotal.clear()
        self.f_gst_amount.clear()
        self.f_total.setText("₹ 0.00")
        self.f_mode.setCurrentIndex(0)
        self.btn_print.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.table.clearSelection()
        self._refresh_invoice_no()
        self.f_qty.setFocus()