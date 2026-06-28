from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QMessageBox,
    QGroupBox, QHeaderView, QFrame, QSplitter,
    QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit,
    QSizePolicy, QAbstractItemView
)
from PySide6.QtCore import Qt, QDate, QThread, Signal
from PySide6.QtGui import QFont, QColor, QIcon

from app.purchases.purchase_service import PurchaseService, PurchaseServiceError
from app.purchases.purchase_model import PaymentMode, PurchaseStatus, PaymentStatus
from datetime import datetime
from decimal import Decimal


# ─── Worker Thread (keeps UI responsive during DB ops) ────────────────────────

class PurchaseWorker(QThread):
    success = Signal(object)
    error   = Signal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn     = fn
        self.args   = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.success.emit(result)
        except Exception as e:
            self.error.emit(str(e))


# ─── Reusable Styled Widgets ──────────────────────────────────────────────────

class SectionBox(QGroupBox):
    def __init__(self, title: str):
        super().__init__(title)
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 13px;
                border: 1px solid #d0d7de;
                border-radius: 6px;
                margin-top: 10px;
                padding: 10px;
                background: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px;
                color: #1a73e8;
            }
        """)


class PrimaryButton(QPushButton):
    def __init__(self, text: str, color: str = "#1a73e8"):
        super().__init__(text)
        self.setMinimumHeight(36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover   {{ background-color: {color}cc; }}
            QPushButton:pressed {{ background-color: {color}99; }}
            QPushButton:disabled {{ background-color: #cccccc; color: #888888; }}
        """)


class StatusBadge(QLabel):
    COLORS = {
        "Paid":             ("#e6f4ea", "#2e7d32"),
        "Partial":          ("#fff8e1", "#f57f17"),
        "Pending":          ("#fce8e6", "#c62828"),
        "Overdue":          ("#fce8e6", "#b71c1c"),
        "Confirmed":        ("#e8f0fe", "#1a73e8"),
        "Cancelled":        ("#f5f5f5", "#757575"),
        "Draft":            ("#f3e5f5", "#7b1fa2"),
    }

    def __init__(self, status: str):
        super().__init__(status)
        bg, fg = self.COLORS.get(status, ("#f5f5f5", "#333333"))
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"""
            QLabel {{
                background: {bg};
                color: {fg};
                border-radius: 10px;
                padding: 2px 10px;
                font-size: 11px;
                font-weight: bold;
            }}
        """)


# ─── Main Purchase Window ─────────────────────────────────────────────────────

class PurchaseWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.service    = PurchaseService()
        self.worker     = None                  # hold reference to prevent GC
        self._products  = []

        self._setup_window()
        self._setup_ui()
        self._apply_window_style()
        self._load_products()
        self._load_purchases()

    # ─── Window Setup ─────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowTitle("Purchase Management — ERP")
        self.resize(1280, 820)
        self.setMinimumSize(900, 600)

    def _apply_window_style(self):
        self.setStyleSheet("""
            QWidget        { background-color: #f8f9fa; font-family: 'Segoe UI', sans-serif; }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
                border: 1px solid #d0d7de;
                border-radius: 5px;
                padding: 5px 8px;
                font-size: 13px;
                background: white;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
            QDoubleSpinBox:focus, QDateEdit:focus {
                border-color: #1a73e8;
            }
            QTableWidget {
                border: 1px solid #d0d7de;
                border-radius: 6px;
                background: white;
                gridline-color: #f0f0f0;
                font-size: 12px;
            }
            QTableWidget::item:selected { background: #e8f0fe; color: #1a73e8; }
            QHeaderView::section {
                background-color: #f1f3f4;
                font-weight: bold;
                font-size: 12px;
                padding: 6px;
                border: none;
                border-bottom: 1px solid #d0d7de;
            }
            QLabel#pageTitle {
                font-size: 20px;
                font-weight: bold;
                color: #1a1a2e;
            }
            QLabel#subTitle {
                font-size: 12px;
                color: #666666;
            }
        """)

    # ─── UI Construction ──────────────────────────────────────────

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        root.addLayout(self._build_header())
        root.addLayout(self._build_summary_cards())

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self._build_form_section())
        splitter.addWidget(self._build_table_section())
        splitter.setSizes([380, 420])

        root.addWidget(splitter, 1)

    def _build_header(self) -> QHBoxLayout:
        layout = QHBoxLayout()

        left = QVBoxLayout()
        title = QLabel("🛒  Purchase Management")
        title.setObjectName("pageTitle")
        sub   = QLabel("Record supplier purchases, track payments and stock")
        sub.setObjectName("subTitle")
        left.addWidget(title)
        left.addWidget(sub)

        right = QHBoxLayout()
        self.btn_refresh = PrimaryButton("⟳  Refresh", "#555555")
        self.btn_export  = PrimaryButton("↓  Export",  "#0f9d58")
        self.btn_refresh.clicked.connect(self._load_purchases)
        right.addWidget(self.btn_refresh)
        right.addWidget(self.btn_export)

        layout.addLayout(left)
        layout.addStretch()
        layout.addLayout(right)
        return layout

    def _build_summary_cards(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(12)

        self.card_today = self._make_card("Today's Purchases",  "₹ —",  "#1a73e8")
        self.card_total = self._make_card("Total Purchase Value","₹ —", "#0f9d58")
        self.card_due   = self._make_card("Total Outstanding",  "₹ —",  "#e53935")
        self.card_count = self._make_card("Total Records",      "—",    "#f4511e")

        for card in [self.card_today, self.card_total, self.card_due, self.card_count]:
            layout.addWidget(card)
        return layout

    def _make_card(self, label: str, value: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(80)
        frame.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 8px;
                border-left: 4px solid {color};
            }}
        """)
        vl = QVBoxLayout(frame)
        vl.setContentsMargins(14, 8, 14, 8)

        lbl = QLabel(label)
        lbl.setStyleSheet("font-size: 11px; color: #666;")

        val = QLabel(value)
        val.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {color};")
        val.setObjectName(f"card_val_{label}")

        vl.addWidget(lbl)
        vl.addWidget(val)
        return frame

    def _build_form_section(self) -> QWidget:
        box = SectionBox("➕  New Purchase Entry")
        grid = QGridLayout(box)
        grid.setSpacing(10)

        # ── Row 0: Supplier Name / GST ─────────────────────────────
        grid.addWidget(QLabel("Supplier Name *"), 0, 0)
        self.inp_supplier = QLineEdit()
        self.inp_supplier.setPlaceholderText("e.g. Shree Hardware Traders")
        grid.addWidget(self.inp_supplier, 0, 1)

        grid.addWidget(QLabel("Supplier GST"), 0, 2)
        self.inp_gst = QLineEdit()
        self.inp_gst.setPlaceholderText("27XXXXX...")
        self.inp_gst.setMaxLength(15)
        grid.addWidget(self.inp_gst, 0, 3)

        # ── Row 1: Product / Unit ──────────────────────────────────
        grid.addWidget(QLabel("Product *"), 1, 0)
        self.inp_product = QComboBox()
        self.inp_product.setEditable(True)
        self.inp_product.setPlaceholderText("Select or type product")
        self.inp_product.currentTextChanged.connect(self._on_product_changed)
        grid.addWidget(self.inp_product, 1, 1)

        grid.addWidget(QLabel("Unit"), 1, 2)
        self.inp_unit = QLineEdit()
        self.inp_unit.setPlaceholderText("pcs / kg / ltr")
        self.inp_unit.setReadOnly(True)
        grid.addWidget(self.inp_unit, 1, 3)

        # ── Row 2: Quantity / Rate ─────────────────────────────────
        grid.addWidget(QLabel("Quantity *"), 2, 0)
        self.inp_qty = QDoubleSpinBox()
        self.inp_qty.setRange(0.001, 99999)
        self.inp_qty.setDecimals(3)
        self.inp_qty.setValue(1)
        self.inp_qty.valueChanged.connect(self._recalculate)
        grid.addWidget(self.inp_qty, 2, 1)

        grid.addWidget(QLabel("Rate (₹) *"), 2, 2)
        self.inp_rate = QDoubleSpinBox()
        self.inp_rate.setRange(0, 9999999)
        self.inp_rate.setDecimals(2)
        self.inp_rate.setPrefix("₹ ")
        self.inp_rate.valueChanged.connect(self._recalculate)
        grid.addWidget(self.inp_rate, 2, 3)

        # ── Row 3: Discount / Other Charges ───────────────────────
        grid.addWidget(QLabel("Discount (%)"), 3, 0)
        self.inp_discount = QDoubleSpinBox()
        self.inp_discount.setRange(0, 100)
        self.inp_discount.setSuffix(" %")
        self.inp_discount.valueChanged.connect(self._recalculate)
        grid.addWidget(self.inp_discount, 3, 1)

        grid.addWidget(QLabel("Other Charges (₹)"), 3, 2)
        self.inp_charges = QDoubleSpinBox()
        self.inp_charges.setRange(0, 99999)
        self.inp_charges.setPrefix("₹ ")
        self.inp_charges.valueChanged.connect(self._recalculate)
        grid.addWidget(self.inp_charges, 3, 3)

        # ── Row 4: Payment Mode / Due Date ────────────────────────
        grid.addWidget(QLabel("Payment Mode *"), 4, 0)
        self.inp_payment = QComboBox()
        for mode in PaymentMode:
            self.inp_payment.addItem(mode.value, mode)
        grid.addWidget(self.inp_payment, 4, 1)

        grid.addWidget(QLabel("Due Date"), 4, 2)
        self.inp_due = QDateEdit()
        self.inp_due.setCalendarPopup(True)
        self.inp_due.setDate(QDate.currentDate().addDays(30))
        grid.addWidget(self.inp_due, 4, 3)

        # ── Row 5: Reference No / Notes ───────────────────────────
        grid.addWidget(QLabel("Reference No"), 5, 0)
        self.inp_ref = QLineEdit()
        self.inp_ref.setPlaceholderText("Supplier invoice / bill no")
        grid.addWidget(self.inp_ref, 5, 1)

        grid.addWidget(QLabel("Notes"), 5, 2)
        self.inp_notes = QLineEdit()
        self.inp_notes.setPlaceholderText("Optional remarks")
        grid.addWidget(self.inp_notes, 5, 3)

        # ── Row 6: Live Calculation Preview ───────────────────────
        calc_frame = QFrame()
        calc_frame.setStyleSheet("""
            QFrame { background: #f1f8e9; border-radius: 6px;
                     border: 1px solid #c5e1a5; padding: 4px; }
        """)
        calc_row = QHBoxLayout(calc_frame)

        self.lbl_subtotal   = QLabel("Subtotal: ₹ 0.00")
        self.lbl_gst        = QLabel("GST: ₹ 0.00")
        self.lbl_total      = QLabel("TOTAL: ₹ 0.00")
        self.lbl_total.setStyleSheet("font-size: 14px; font-weight: bold; color: #2e7d32;")

        for w in [self.lbl_subtotal, self.lbl_gst, self.lbl_total]:
            calc_row.addWidget(w)
            calc_row.addStretch()

        grid.addWidget(calc_frame, 6, 0, 1, 4)

        # ── Row 7: Action Buttons ──────────────────────────────────
        btn_row = QHBoxLayout()
        self.btn_save   = PrimaryButton("💾  Save Purchase",  "#1a73e8")
        self.btn_clear  = PrimaryButton("✕  Clear Form",     "#757575")
        self.btn_save.clicked.connect(self._save_purchase)
        self.btn_clear.clicked.connect(self._clear_form)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_clear)
        btn_row.addWidget(self.btn_save)

        grid.addLayout(btn_row, 7, 0, 1, 4)
        return box

    def _build_table_section(self) -> QWidget:
        box = SectionBox("📋  Purchase Records")

        vl = QVBoxLayout(box)

        # Search bar
        search_row = QHBoxLayout()
        self.inp_search = QLineEdit()
        self.inp_search.setPlaceholderText("🔍  Search by supplier, product, purchase no...")
        self.inp_search.textChanged.connect(self._on_search)
        self.inp_search.setFixedHeight(34)
        search_row.addWidget(self.inp_search)
        vl.addLayout(search_row)

        # Table
        cols = [
            "Purchase No", "Date", "Supplier", "Product",
            "Qty", "Rate", "GST%", "Subtotal",
            "GST Amt", "Total", "Payment", "Status"
        ]
        self.table = QTableWidget(0, len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(32)
        self.table.setStyleSheet("alternate-background-color: #f8f9fa;")
        vl.addWidget(self.table)

        return box

    # ─── Logic: Products ──────────────────────────────────────────

    def _load_products(self):
        try:
            self._products = self.service.get_all_products()
            self.inp_product.clear()
            for p in self._products:
                self.inp_product.addItem(p.product_name, p)
        except Exception as e:
            self._show_error("Failed to load products", str(e))

    def _on_product_changed(self, name: str):
        for p in self._products:
            if p.product_name == name:
                self.inp_unit.setText(getattr(p, "unit", "") or "")
                gst = float(p.gst_percent or 0)
                self._recalculate()
                return

    # ─── Logic: Live Calculation ──────────────────────────────────

    def _recalculate(self):
        try:
            qty      = Decimal(str(self.inp_qty.value()))
            rate     = Decimal(str(self.inp_rate.value()))
            disc_pct = Decimal(str(self.inp_discount.value()))
            charges  = Decimal(str(self.inp_charges.value()))

            # Fetch GST from selected product
            gst_pct = Decimal("0")
            name    = self.inp_product.currentText()
            for p in self._products:
                if p.product_name == name:
                    gst_pct = Decimal(str(float(p.gst_percent or 0)))
                    break

            gross       = qty * rate
            disc_amt    = (gross * disc_pct / 100).quantize(Decimal("0.01"))
            subtotal    = gross - disc_amt
            gst_amt     = (subtotal * gst_pct / 100).quantize(Decimal("0.01"))
            total       = subtotal + gst_amt + charges

            self.lbl_subtotal.setText(f"Subtotal: ₹ {subtotal:,.2f}")
            self.lbl_gst.setText(f"GST ({gst_pct}%): ₹ {gst_amt:,.2f}")
            self.lbl_total.setText(f"TOTAL: ₹ {total:,.2f}")
        except Exception:
            pass

    # ─── Logic: Save Purchase ─────────────────────────────────────

    def _save_purchase(self):
        if not self._validate_form():
            return

        self.btn_save.setEnabled(False)
        self.btn_save.setText("Saving…")

        due_date = datetime.combine(self.inp_due.date().toPython(), datetime.min.time())

        self.worker = PurchaseWorker(
            self.service.add_purchase,
            supplier_name   = self.inp_supplier.text().strip(),
            supplier_gst    = self.inp_gst.text().strip(),
            product_name    = self.inp_product.currentText(),
            quantity        = self.inp_qty.value(),
            rate            = self.inp_rate.value(),
            payment_mode    = self.inp_payment.currentData(),
            discount_percent= self.inp_discount.value(),
            other_charges   = self.inp_charges.value(),
            reference_no    = self.inp_ref.text().strip(),
            notes           = self.inp_notes.text().strip(),
            due_date        = due_date,
        )
        self.worker.success.connect(self._on_save_success)
        self.worker.error.connect(self._on_save_error)
        self.worker.start()

    def _on_save_success(self, purchase):
        self.btn_save.setEnabled(True)
        self.btn_save.setText("💾  Save Purchase")
        QMessageBox.information(
            self, "Purchase Saved",
            f"✅ Purchase {purchase.purchase_no} recorded successfully!\n"
            f"Total: ₹ {purchase.total_amount:,.2f}"
        )
        self._clear_form()
        self._load_purchases()
        self._update_summary_cards()

    def _on_save_error(self, error_msg: str):
        self.btn_save.setEnabled(True)
        self.btn_save.setText("💾  Save Purchase")
        self._show_error("Save Failed", error_msg)

    # ─── Logic: Load & Display Purchases ──────────────────────────

    def _load_purchases(self):
        try:
            purchases = self.service.get_all_purchases()
            self._populate_table(purchases)
            self._update_summary_cards()
        except Exception as e:
            self._show_error("Load Failed", str(e))

    def _on_search(self, keyword: str):
        try:
            if keyword.strip():
                purchases = self.service.search_purchases(keyword.strip())
            else:
                purchases = self.service.get_all_purchases()
            self._populate_table(purchases)
        except Exception as e:
            self._show_error("Search Failed", str(e))

    def _populate_table(self, purchases: list):
        self.table.setRowCount(0)
        for row_idx, p in enumerate(purchases):
            self.table.insertRow(row_idx)
            values = [
                p.purchase_no,
                p.purchase_date.strftime("%d-%m-%Y") if p.purchase_date else "—",
                p.supplier_name,
                p.product_name,
                f"{float(p.quantity_ordered):,.3f}",
                f"₹ {float(p.rate):,.2f}",
                f"{float(p.gst_percent):.1f}%",
                f"₹ {float(p.subtotal):,.2f}",
                f"₹ {float(p.gst_amount):,.2f}",
                f"₹ {float(p.total_amount):,.2f}",
                p.payment_mode.value if p.payment_mode else "—",
                p.payment_status.value if p.payment_status else "—",
            ]
            for col_idx, val in enumerate(values):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

            # Color-code payment status column
            status_val = p.payment_status.value if p.payment_status else ""
            colors = {
                "Paid":    QColor("#e6f4ea"),
                "Partial": QColor("#fff8e1"),
                "Pending": QColor("#fce8e6"),
                "Overdue": QColor("#ffebee"),
            }
            if status_val in colors:
                for col in range(self.table.columnCount()):
                    self.table.item(row_idx, col).setBackground(colors[status_val])

    def _update_summary_cards(self):
        try:
            today_val = self.service.get_today_purchase_value()
            total_val = self.service.get_total_purchase_value()
            purchases = self.service.get_all_purchases()
            outstanding = sum(float(p.balance_due or 0) for p in purchases)
            count = len(purchases)

            def _set(card, text):
                for child in card.findChildren(QLabel):
                    if child.styleSheet() and "font-size: 18px" in child.styleSheet():
                        child.setText(text)
                        break

            _set(self.card_today, f"₹ {today_val:,.2f}")
            _set(self.card_total, f"₹ {total_val:,.2f}")
            _set(self.card_due,   f"₹ {outstanding:,.2f}")
            _set(self.card_count, str(count))
        except Exception:
            pass

    # ─── Form Helpers ─────────────────────────────────────────────

    def _validate_form(self) -> bool:
        errors = []
        if not self.inp_supplier.text().strip():
            errors.append("• Supplier Name is required")
        if not self.inp_product.currentText().strip():
            errors.append("• Product is required")
        if self.inp_qty.value() <= 0:
            errors.append("• Quantity must be greater than 0")
        if self.inp_rate.value() <= 0:
            errors.append("• Rate must be greater than 0")
        if errors:
            QMessageBox.warning(self, "Validation Error", "\n".join(errors))
            return False
        return True

    def _clear_form(self):
        self.inp_supplier.clear()
        self.inp_gst.clear()
        self.inp_qty.setValue(1)
        self.inp_rate.setValue(0)
        self.inp_discount.setValue(0)
        self.inp_charges.setValue(0)
        self.inp_ref.clear()
        self.inp_notes.clear()
        self.inp_due.setDate(QDate.currentDate().addDays(30))
        self.inp_product.setCurrentIndex(0)
        self._recalculate()

    def _show_error(self, title: str, message: str):
        QMessageBox.critical(self, title, f"❌ {message}")