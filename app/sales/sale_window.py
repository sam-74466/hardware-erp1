from __future__ import annotations

import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QLineEdit, QPushButton, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QSplitter,
    QScrollArea, QAbstractItemView, QSpinBox, QCheckBox,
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
ORANGE        = "#F97316"

PAYMENT_MODES = ["Cash", "UPI", "Card", "Bank Transfer", "Credit", "Cheque"]

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QLabel#page_title {{ font-size: 17px; font-weight: bold; color: {TEXT_MAIN}; }}
QLabel#invoice_label {{ font-size: 14px; font-weight: bold; color: {TEXT_ACCENT}; padding: 4px 0; }}
QLabel#section_label {{
    font-size: 10px; font-weight: bold; color: {TEXT_SUB};
    letter-spacing: 2px; padding-top: 8px;
}}
QLabel#field_label {{ font-size: 12px; color: {TEXT_SUB}; padding-top: 4px; }}
QLabel#total_label {{ font-size: 20px; font-weight: bold; color: {SUCCESS}; padding: 6px 0; }}
QLabel#gst_off_notice {{
    font-size: 11px; color: {WARNING};
    background-color: #2d1f00;
    border: 1px solid {WARNING};
    border-radius: 4px;
    padding: 4px 8px;
}}
QCheckBox {{
    color: {TEXT_MAIN};
    font-size: 13px;
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 18px; height: 18px;
    border: 2px solid {SURFACE_LIGHT};
    border-radius: 4px;
    background-color: {SURFACE};
}}
QCheckBox::indicator:checked {{
    background-color: {PRIMARY};
    border-color: {PRIMARY};
}}
QCheckBox::indicator:hover {{ border-color: {PRIMARY}; }}
QLineEdit, QComboBox, QSpinBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{ border: 1px solid {PRIMARY}; }}
QLineEdit:read-only {{ background-color: #0d1424; color: {TEXT_SUB}; }}
QComboBox::drop-down {{ border: none; padding-right: 8px; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID}; color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton {{ border-radius: 6px; padding: 9px 18px; font-size: 13px; font-weight: 500; }}
QPushButton#btn_add_item {{ background-color: #0d7a3e; color: white; border: none; }}
QPushButton#btn_add_item:hover {{ background-color: #0a6232; }}
QPushButton#btn_save {{ background-color: {PRIMARY}; color: white; border: none; }}
QPushButton#btn_save:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_print {{ background-color: {ORANGE}; color: white; border: none; }}
QPushButton#btn_print:hover {{ background-color: #c2410c; }}
QPushButton#btn_delete {{
    background-color: #7f1d1d; color: #fca5a5; border: 1px solid {DANGER};
}}
QPushButton#btn_delete:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_clear {{
    background-color: transparent; color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_clear:hover {{ background-color: {SURFACE_LIGHT}; color: {TEXT_MAIN}; }}
QPushButton:disabled {{ color: {SURFACE_LIGHT}; border-color: {SURFACE_LIGHT}; }}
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


class SaleWindow(QWidget):

    CART_COLUMNS    = [("Product", 160), ("Qty", 55), ("Rate ₹", 80), ("GST%", 55), ("Total ₹", 95), ("", 36)]
    HISTORY_COLUMNS = [("Invoice", 100), ("Customer", 130), ("Items", 45), ("GST", 45), ("Total ₹", 100), ("Mode", 75), ("Date", 130)]

    def __init__(self):
        super().__init__()
        self.service = SaleService()
        self._cart: list = []
        self._all_sales: list = []
        self._search_timer: QTimer | None = None
        self._selected_invoice: str | None = None

        self.setWindowTitle("Sales / Billing — Pawar Hardware ERP")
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

        self._splitter = QSplitter(Qt.Horizontal)
        self._splitter.setHandleWidth(2)
        self._splitter.addWidget(self._build_form_panel())
        self._splitter.addWidget(self._build_history_panel())
        root.addWidget(self._splitter)

        self._load_customers()
        self._load_products()
        self.load_sales()

        # Maximize after layout is built, then fix splitter proportions
        self.showMaximized()
        QTimer.singleShot(150, self._fix_splitter)

    def _fix_splitter(self):
        """Called after maximize — sets splitter at 38/62 of actual window width."""
        total = self._splitter.width()
        if total > 100:
            self._splitter.setSizes([int(total * 0.38), int(total * 0.62)])

    # ── FORM PANEL ────────────────────────────────────────────────────────────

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

        self.invoice_label = QLabel("Invoice No: —")
        self.invoice_label.setObjectName("invoice_label")
        form.addWidget(self.invoice_label)
        form.addWidget(_divider())

        # ── GST Toggle ────────────────────────────────────────────────────────
        form.addWidget(_lbl("GST SETTINGS", "section_label"))

        self.gst_checkbox = QCheckBox("  Apply GST on this invoice")
        self.gst_checkbox.setChecked(True)
        self.gst_checkbox.toggled.connect(self._on_gst_toggle)
        form.addWidget(self.gst_checkbox)

        self.gst_notice = QLabel("⚠️  GST disabled — selling without GST")
        self.gst_notice.setObjectName("gst_off_notice")
        self.gst_notice.setVisible(False)
        form.addWidget(self.gst_notice)

        form.addWidget(_divider())

        # ── Customer ──────────────────────────────────────────────────────────
        form.addWidget(_lbl("CUSTOMER", "section_label"))
        form.addWidget(_lbl("Customer Name *"))
        self.f_customer = QComboBox()
        self.f_customer.setEditable(True)
        form.addWidget(self.f_customer)

        # ── Add Product ───────────────────────────────────────────────────────
        form.addWidget(_lbl("ADD PRODUCT TO CART", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Product"))
        self.f_product = QComboBox()
        self.f_product.setEditable(True)
        self.f_product.currentTextChanged.connect(self._load_product_preview)
        form.addWidget(self.f_product)

        row_info = QHBoxLayout()
        col_rate = QVBoxLayout()
        col_rate.addWidget(_lbl("Rate ₹"))
        self.preview_rate = QLineEdit()
        self.preview_rate.setReadOnly(True)
        col_rate.addWidget(self.preview_rate)

        col_gst = QVBoxLayout()
        col_gst.addWidget(_lbl("GST %"))
        self.preview_gst = QLineEdit()
        self.preview_gst.setReadOnly(True)
        col_gst.addWidget(self.preview_gst)

        row_info.addLayout(col_rate)
        row_info.addLayout(col_gst)
        form.addLayout(row_info)

        self.stock_label = QLabel("Stock: —")
        self.stock_label.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        form.addWidget(self.stock_label)

        col_qty = QVBoxLayout()
        col_qty.addWidget(_lbl("Quantity"))
        self.f_qty = QSpinBox()
        self.f_qty.setRange(1, 99999)
        self.f_qty.setValue(1)
        col_qty.addWidget(self.f_qty)
        form.addLayout(col_qty)

        self.btn_add_item = QPushButton("➕  Add to Cart")
        self.btn_add_item.setObjectName("btn_add_item")
        self.btn_add_item.setMinimumHeight(38)
        self.btn_add_item.clicked.connect(self._add_to_cart)
        form.addWidget(self.btn_add_item)

        # ── Cart ──────────────────────────────────────────────────────────────
        form.addWidget(_lbl("CART ITEMS", "section_label"))
        form.addWidget(_divider())

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(len(self.CART_COLUMNS))
        self.cart_table.setHorizontalHeaderLabels([c[0] for c in self.CART_COLUMNS])
        self.cart_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setMinimumHeight(160)
        hh = self.cart_table.horizontalHeader()
        for i, (_, w) in enumerate(self.CART_COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.cart_table.setColumnWidth(i, w)
        hh.setStretchLastSection(False)
        form.addWidget(self.cart_table)

        form.addWidget(_lbl("Payment Mode"))
        self.f_mode = QComboBox()
        self.f_mode.addItems(PAYMENT_MODES)
        form.addWidget(self.f_mode)

        self.f_total_label = QLabel("₹ 0.00")
        self.f_total_label.setObjectName("total_label")
        form.addWidget(self.f_total_label)

        form.addStretch()
        scroll.setWidget(fw)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_bar = QWidget()
        bl = QVBoxLayout(btn_bar)
        bl.setContentsMargins(14, 8, 14, 0)
        bl.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Sale")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(42)
        self.btn_save.clicked.connect(self.save_sale)

        row_btns = QHBoxLayout()
        self.btn_print = QPushButton("🖨  Print Invoice")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_invoice)

        self.btn_clear = QPushButton("↩  Clear")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        row_btns.addWidget(self.btn_print)
        row_btns.addWidget(self.btn_clear)

        bl.addWidget(self.btn_save)
        bl.addLayout(row_btns)

        ol.addWidget(scroll)
        ol.addWidget(btn_bar)
        return outer

    # ── HISTORY PANEL ─────────────────────────────────────────────────────────

    def _build_history_panel(self) -> QWidget:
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

        self.btn_delete = QPushButton("🗑  Delete Sale")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_sale)

        toolbar.addWidget(self.search_input, stretch=3)
        toolbar.addWidget(self.btn_today)
        toolbar.addWidget(self.btn_delete)
        layout.addLayout(toolbar)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(len(self.HISTORY_COLUMNS))
        self.history_table.setHorizontalHeaderLabels([c[0] for c in self.HISTORY_COLUMNS])
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.setSortingEnabled(True)
        self.history_table.cellClicked.connect(self._on_history_click)
        self.history_table.cellDoubleClicked.connect(self._show_invoice_details)

        hh = self.history_table.horizontalHeader()
        for i, (_, w) in enumerate(self.HISTORY_COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.history_table.setColumnWidth(i, w)
        layout.addWidget(self.history_table)

        self.summary_label = QLabel("")
        self.summary_label.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px; padding: 4px 0;")
        layout.addWidget(self.summary_label)

        layout.addWidget(_lbl("INVOICE ITEMS  (double-click row above to load)", "section_label"))
        self.detail_table = QTableWidget()
        self.detail_table.setColumnCount(5)
        self.detail_table.setHorizontalHeaderLabels(["Product", "Qty", "Rate ₹", "GST%", "Total ₹"])
        self.detail_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.detail_table.verticalHeader().setVisible(False)
        self.detail_table.horizontalHeader().setStretchLastSection(True)
        self.detail_table.setMaximumHeight(160)
        layout.addWidget(self.detail_table)

        return panel

    # ── LOAD DATA ─────────────────────────────────────────────────────────────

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
        self._load_product_preview()

    def _refresh_invoice_no(self):
        self.invoice_label.setText(f"Invoice No: {self.service.generate_invoice_no()}")

    def _load_product_preview(self):
        name = self.f_product.currentText().strip()
        if not name:
            return
        try:
            product = self.service.get_product(name)
            if not product:
                self.preview_rate.clear()
                self.preview_gst.clear()
                self.stock_label.setText("Stock: —")
                return

            self.preview_rate.setText(str(product.selling_price or 0))
            gst_val = float(product.gst_percent or 0)
            # Show 0% if GST disabled
            self.preview_gst.setText(
                str(gst_val) if self.gst_checkbox.isChecked() else "0 (GST OFF)"
            )

            stock = int(product.stock_quantity or 0)
            alert = int(getattr(product, "min_stock_alert", 10) or 10)
            if stock <= 0:
                self.stock_label.setText("❌  OUT OF STOCK")
                self.stock_label.setStyleSheet(f"color: {DANGER}; font-size: 12px; font-weight: bold;")
                self.btn_add_item.setEnabled(False)
            elif stock <= alert:
                self.stock_label.setText(f"⚠️  Low Stock: {stock} left")
                self.stock_label.setStyleSheet(f"color: {WARNING}; font-size: 12px; font-weight: bold;")
                self.btn_add_item.setEnabled(True)
            else:
                self.stock_label.setText(f"✅  In Stock: {stock}")
                self.stock_label.setStyleSheet(f"color: {SUCCESS}; font-size: 12px;")
                self.btn_add_item.setEnabled(True)
        except Exception:
            pass

    # ── GST TOGGLE ────────────────────────────────────────────────────────────

    def _on_gst_toggle(self, checked: bool):
        self.gst_notice.setVisible(not checked)
        self._refresh_cart_table()     # recalculate totals
        self._load_product_preview()   # refresh GST preview text

    def _gst_on(self) -> bool:
        return self.gst_checkbox.isChecked()

    # ── CART ──────────────────────────────────────────────────────────────────

    def _add_to_cart(self):
        name = self.f_product.currentText().strip()
        if not name:
            QMessageBox.warning(self, "Validation", "Please select a product!")
            return
        try:
            product = self.service.get_product(name)
            if not product:
                QMessageBox.warning(self, "Not Found", f"Product '{name}' not found.")
                return

            qty   = self.f_qty.value()
            stock = int(product.stock_quantity or 0)
            existing_qty = sum(i["quantity"] for i in self._cart if i["product_name"] == name)
            if existing_qty + qty > stock:
                QMessageBox.warning(
                    self, "Insufficient Stock",
                    f"Only {stock} in stock. Already in cart: {existing_qty}."
                )
                return

            rate    = float(product.selling_price or 0)
            gst_pct = float(product.gst_percent or 0)

            for item in self._cart:
                if item["product_name"] == name:
                    item["quantity"] += qty
                    break
            else:
                self._cart.append({
                    "product_name": name,
                    "quantity":     qty,
                    "rate":         rate,
                    "gst_pct":      gst_pct,
                })

            self.f_qty.setValue(1)
            self._refresh_cart_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _refresh_cart_table(self):
        gst_on = self._gst_on()
        self.cart_table.setRowCount(len(self._cart))
        grand_total = 0.0

        for row, item in enumerate(self._cart):
            qty     = item["quantity"]
            rate    = item["rate"]
            gst_pct = item["gst_pct"]
            subtotal   = round(qty * rate, 2)
            gst_amount = round(subtotal * gst_pct / 100, 2) if gst_on else 0.0
            total      = round(subtotal + gst_amount, 2)

            self.cart_table.setItem(row, 0, QTableWidgetItem(item["product_name"]))
            self.cart_table.setItem(row, 1, QTableWidgetItem(str(qty)))
            self.cart_table.setItem(row, 2, QTableWidgetItem(f"{rate:,.2f}"))

            gst_cell = QTableWidgetItem(f"{gst_pct:.0f}%" if gst_on else "—")
            if not gst_on:
                gst_cell.setForeground(QColor(WARNING))
            self.cart_table.setItem(row, 3, gst_cell)

            total_cell = QTableWidgetItem(f"₹{total:,.2f}")
            total_cell.setForeground(QColor(SUCCESS))
            self.cart_table.setItem(row, 4, total_cell)

            remove_btn = QPushButton("✕")
            remove_btn.setStyleSheet(
                f"background:{DANGER}; color:white; border-radius:4px; font-size:11px;")
            remove_btn.setFixedSize(28, 24)
            remove_btn.clicked.connect(lambda _, r=row: self._remove_cart_item(r))
            self.cart_table.setCellWidget(row, 5, remove_btn)

            grand_total += total

        color = WARNING if not gst_on else SUCCESS
        self.f_total_label.setText(f"₹ {grand_total:,.2f}")
        self.f_total_label.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {color}; padding: 6px 0;")

    def _remove_cart_item(self, row: int):
        if 0 <= row < len(self._cart):
            del self._cart[row]
            self._refresh_cart_table()

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save_sale(self):
        customer = self.f_customer.currentText().strip()
        if not customer:
            QMessageBox.warning(self, "Validation", "Please select/enter a customer!")
            return
        if not self._cart:
            QMessageBox.warning(self, "Validation", "Cart is empty. Add at least one product!")
            return

        gst_on = self._gst_on()
        if not gst_on:
            confirm = QMessageBox.question(
                self, "GST Disabled",
                "You are saving this invoice WITHOUT GST.\n\nProceed?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if confirm != QMessageBox.Yes:
                return

        try:
            cart_payload = [
                {"product_name": i["product_name"], "quantity": i["quantity"]}
                for i in self._cart
            ]
            invoice_no = self.service.add_sale(
                customer_name = customer,
                cart_items    = cart_payload,
                payment_mode  = self.f_mode.currentText(),
                gst_applied   = gst_on,
            )
            label = "WITH GST" if gst_on else "WITHOUT GST"
            QMessageBox.information(
                self, "Saved",
                f"✅ Sale saved ({label})!\nInvoice: {invoice_no}\nItems: {len(cart_payload)}"
            )
            self.clear_form()
            self._load_products()
            self.load_sales()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_sale(self):
        if not self._selected_invoice:
            QMessageBox.warning(self, "Select", "Please select an invoice to delete.")
            return

        row = self.history_table.currentRow()
        customer = self.history_table.item(row, 1).text() if row >= 0 else "?"

        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete invoice <b>{self._selected_invoice}</b> for <b>{customer}</b>?<br><br>"
            f"Stock will be restored automatically.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                success = self.service.delete_sale(self._selected_invoice)
                if success:
                    QMessageBox.information(
                        self, "Deleted",
                        f"✅ Invoice {self._selected_invoice} deleted. Stock restored."
                    )
                    self._selected_invoice = None
                    self.btn_delete.setEnabled(False)
                    self.btn_print.setEnabled(False)
                    self.detail_table.setRowCount(0)
                    self._load_products()
                    self.load_sales()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def print_invoice(self):
        if not self._selected_invoice:
            QMessageBox.warning(self, "Select", "Please select an invoice row first.")
            return
        sale = self.service.get_sale_by_invoice(self._selected_invoice)
        if not sale:
            QMessageBox.warning(self, "Error", "Invoice not found.")
            return
        try:
            from app.invoices.invoice_pdf import InvoicePDF
            filename = InvoicePDF.generate(sale)
            QMessageBox.information(self, "Success", f"✅ Invoice created:\n{filename}")
            if os.path.exists(filename):
                webbrowser.open(f"file:///{os.path.abspath(filename)}")
        except Exception as e:
            QMessageBox.critical(self, "Print Error", str(e))

    # ── HISTORY TABLE ─────────────────────────────────────────────────────────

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
            self._populate_history(sales)
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_history(self, sales: list):
        self.history_table.setSortingEnabled(False)
        self.history_table.setRowCount(len(sales))
        total_revenue = 0.0

        for row, s in enumerate(sales):
            total = float(s.total_amount or 0)
            total_revenue += total
            date_str    = s.sale_date.strftime("%d-%m-%Y  %H:%M") if s.sale_date else ""
            item_count  = len(s.items) if s.items else 0
            gst_tag     = "Yes" if getattr(s, "gst_applied", True) else "No"

            values = [
                s.invoice_no or "",
                s.customer_name or "",
                str(item_count),
                gst_tag,
                f"₹{total:,.2f}",
                s.payment_mode or "Cash",
                date_str,
            ]
            for col, val in enumerate(values):
                cell = QTableWidgetItem(val)
                cell.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 3:   # GST column
                    cell.setForeground(
                        QColor(SUCCESS) if val == "Yes" else QColor(WARNING))
                if col == 4:
                    cell.setForeground(QColor(SUCCESS))
                self.history_table.setItem(row, col, cell)
            self.history_table.setRowHeight(row, 32)

        self.history_table.setSortingEnabled(True)
        count = len(sales)
        self.record_count.setText(f"{count} invoice{'s' if count != 1 else ''}")
        self.summary_label.setText(
            f"  {count} invoices   |   Total Revenue: ₹{total_revenue:,.2f}")

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_sales)
        self._search_timer.start(250)

    def _on_history_click(self, row: int, _col: int):
        item = self.history_table.item(row, 0)
        if item:
            self._selected_invoice = item.text()
            self.btn_print.setEnabled(True)
            self.btn_delete.setEnabled(True)

    def _show_invoice_details(self, row: int, _col: int):
        item = self.history_table.item(row, 0)
        if not item:
            return
        sale = self.service.get_sale_by_invoice(item.text())
        if not sale:
            return
        items = sale.items or []
        self.detail_table.setRowCount(len(items))
        for r, i in enumerate(items):
            self.detail_table.setItem(r, 0, QTableWidgetItem(i.product_name or ""))
            self.detail_table.setItem(r, 1, QTableWidgetItem(str(i.quantity)))
            self.detail_table.setItem(r, 2, QTableWidgetItem(f"₹{float(i.rate or 0):,.2f}"))
            self.detail_table.setItem(r, 3, QTableWidgetItem(f"{float(i.gst_percent or 0):.0f}%"))
            self.detail_table.setItem(r, 4, QTableWidgetItem(f"₹{float(i.total_amount or 0):,.2f}"))

    def clear_form(self):
        self._cart = []
        self.cart_table.setRowCount(0)
        self.f_qty.setValue(1)
        self.f_total_label.setText("₹ 0.00")
        self.f_total_label.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {SUCCESS}; padding: 6px 0;")
        self.f_mode.setCurrentIndex(0)
        self.gst_checkbox.setChecked(True)
        self.gst_notice.setVisible(False)
        self.btn_print.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self._selected_invoice = None
        self.detail_table.setRowCount(0)
        self._refresh_invoice_no()