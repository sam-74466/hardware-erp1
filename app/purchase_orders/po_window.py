from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QSplitter, QScrollArea, QTextEdit,
    QComboBox, QDoubleSpinBox, QSpinBox, QAbstractItemView, QDateEdit
)
from PySide6.QtCore import Qt, QTimer, QDate
from PySide6.QtGui import QColor

from app.purchase_orders.po_service import POService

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
ORANGE        = "#E8620A"

STATUS_COLORS = {
    "Draft":     "#334155",
    "Sent":      "#2563EB",
    "Received":  "#22C55E",
    "Cancelled": "#EF4444",
}

UNITS = ["PCS", "KG", "GMS", "MTR", "CM", "LTR", "ML",
         "BOX", "SET", "PAIR", "ROLL", "BAG", "BUNDLE"]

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
QLabel#po_no_badge {{
    font-size: 13px;
    font-weight: bold;
    color: {ORANGE};
    padding: 4px 10px;
    background-color: #1a2033;
    border: 1px solid {ORANGE};
    border-radius: 6px;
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
QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox, QDateEdit, QTextEdit {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus,
QSpinBox:focus, QDateEdit:focus, QTextEdit:focus {{
    border: 1px solid {PRIMARY};
}}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
}}
QDateEdit::drop-down {{ border: none; padding-right: 6px; }}
QPushButton {{
    border-radius: 6px;
    padding: 9px 16px;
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
QPushButton#btn_print {{
    background-color: {ORANGE};
    color: white;
    border: none;
}}
QPushButton#btn_print:hover {{ background-color: #c04e00; }}
QPushButton#btn_convert {{
    background-color: #14532d;
    color: #86efac;
    border: 1px solid {SUCCESS};
}}
QPushButton#btn_convert:hover {{ background-color: {SUCCESS}; color: white; }}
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


class PurchaseOrderWindow(QWidget):

    COLUMNS = [
        ("PO No",      90),
        ("Date",       90),
        ("Supplier",  150),
        ("Product",   140),
        ("Qty",        50),
        ("Unit",       50),
        ("Rate ₹",     80),
        ("GST %",      55),
        ("Total ₹",    90),
        ("Status",     80),
    ]

    def __init__(self):
        super().__init__()
        self.service = POService()
        self.selected_po_id: int | None = None

        self.setWindowTitle("Purchase Orders — Pawar Hardware ERP")
        self.resize(1200, 700)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("📑  Purchase Orders")
        title.setObjectName("page_title")
        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        root.addLayout(header)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form())
        splitter.addWidget(self._build_table())
        splitter.setSizes([350, 850])
        root.addWidget(splitter)

        self.load_pos()

    # ── FORM ─────────────────────────────────────────────────────────────────

    def _build_form(self) -> QWidget:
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

        # PO number badge
        self.po_no_badge = QLabel(f"PO No:  {self.service.generate_po_no()}")
        self.po_no_badge.setObjectName("po_no_badge")
        form.addWidget(self.po_no_badge)
        form.addSpacing(6)

        # Supplier section
        form.addWidget(_lbl("SUPPLIER", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Supplier Name *"))
        self.f_supplier = QLineEdit()
        self.f_supplier.setPlaceholderText("Supplier company name")
        form.addWidget(self.f_supplier)

        form.addWidget(_lbl("Supplier Mobile"))
        self.f_sup_mobile = QLineEdit()
        self.f_sup_mobile.setPlaceholderText("+91 XXXXX XXXXX")
        form.addWidget(self.f_sup_mobile)

        form.addWidget(_lbl("Supplier GSTIN"))
        self.f_sup_gst = QLineEdit()
        self.f_sup_gst.setPlaceholderText("27XXXXX0000X1ZX")
        form.addWidget(self.f_sup_gst)

        form.addWidget(_lbl("Supplier Address"))
        self.f_sup_addr = QLineEdit()
        self.f_sup_addr.setPlaceholderText("City, State")
        form.addWidget(self.f_sup_addr)

        # Product section
        form.addWidget(_lbl("PRODUCT", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Product Name *"))
        self.f_product = QLineEdit()
        self.f_product.setPlaceholderText("Item description")
        form.addWidget(self.f_product)

        form.addWidget(_lbl("HSN Code"))
        self.f_hsn = QLineEdit()
        self.f_hsn.setPlaceholderText("Optional")
        form.addWidget(self.f_hsn)

        row_qu = QHBoxLayout()
        col_qty = QVBoxLayout()
        col_qty.addWidget(_lbl("Quantity *"))
        self.f_qty = QSpinBox()
        self.f_qty.setRange(1, 999999)
        self.f_qty.valueChanged.connect(self._update_total_preview)
        col_qty.addWidget(self.f_qty)

        col_unit = QVBoxLayout()
        col_unit.addWidget(_lbl("Unit"))
        self.f_unit = QComboBox()
        self.f_unit.addItems(UNITS)
        col_unit.addWidget(self.f_unit)

        row_qu.addLayout(col_qty)
        row_qu.addLayout(col_unit)
        form.addLayout(row_qu)

        row_rg = QHBoxLayout()
        col_rate = QVBoxLayout()
        col_rate.addWidget(_lbl("Rate (₹) *"))
        self.f_rate = QDoubleSpinBox()
        self.f_rate.setRange(0, 9_999_999)
        self.f_rate.setDecimals(2)
        self.f_rate.setGroupSeparatorShown(True)
        self.f_rate.valueChanged.connect(self._update_total_preview)
        col_rate.addWidget(self.f_rate)

        col_gst = QVBoxLayout()
        col_gst.addWidget(_lbl("GST %"))
        self.f_gst = QDoubleSpinBox()
        self.f_gst.setRange(0, 28)
        self.f_gst.setDecimals(0)
        self.f_gst.valueChanged.connect(self._update_total_preview)
        col_gst.addWidget(self.f_gst)

        row_rg.addLayout(col_rate)
        row_rg.addLayout(col_gst)
        form.addLayout(row_rg)

        self.total_preview = QLabel("Total: ₹0.00")
        self.total_preview.setStyleSheet(
            f"color: {ORANGE}; font-size: 13px; font-weight: bold; padding-top: 2px;")
        form.addWidget(self.total_preview)

        # Delivery & remarks
        form.addWidget(_lbl("OTHER", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Delivery Date"))
        self.f_delivery = QDateEdit()
        self.f_delivery.setCalendarPopup(True)
        self.f_delivery.setDate(QDate.currentDate().addDays(7))
        self.f_delivery.setDisplayFormat("dd-MM-yyyy")
        form.addWidget(self.f_delivery)

        form.addWidget(_lbl("Remarks"))
        self.f_remarks = QTextEdit()
        self.f_remarks.setFixedHeight(55)
        self.f_remarks.setPlaceholderText("Notes / special instructions…")
        form.addWidget(self.f_remarks)

        form.addStretch()
        scroll.setWidget(fw)

        # Buttons
        btn_bar = QWidget()
        bl = QVBoxLayout(btn_bar)
        bl.setContentsMargins(14, 8, 14, 0)
        bl.setSpacing(6)

        self.btn_save = QPushButton("💾  Save PO")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_po)

        self.btn_update = QPushButton("✏️  Update PO")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self.update_po)

        row1 = QHBoxLayout()
        self.btn_print = QPushButton("🖨  Print PO")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_po)

        self.btn_convert = QPushButton("✅  Convert to Purchase")
        self.btn_convert.setObjectName("btn_convert")
        self.btn_convert.setEnabled(False)
        self.btn_convert.clicked.connect(self.convert_to_purchase)
        row1.addWidget(self.btn_print)
        row1.addWidget(self.btn_convert)

        row2 = QHBoxLayout()
        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_po)

        self.btn_clear = QPushButton("↩  Clear")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)
        row2.addWidget(self.btn_delete)
        row2.addWidget(self.btn_clear)

        bl.addWidget(self.btn_save)
        bl.addWidget(self.btn_update)
        bl.addLayout(row1)
        bl.addLayout(row2)

        ol.addWidget(scroll)
        ol.addWidget(btn_bar)
        return outer

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search PO no, supplier, product, status…")
        self.search_input.textChanged.connect(self._on_search)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All Status", "Draft", "Sent", "Received", "Cancelled"])
        self.status_filter.currentTextChanged.connect(lambda _: self.load_pos())

        toolbar.addWidget(self.search_input, stretch=1)
        toolbar.addWidget(self.status_filter)
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self.select_po)

        hh = self.table.horizontalHeader()
        for i, (_, w) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, w)
        hh.setStretchLastSection(True)

        layout.addWidget(self.table)
        return panel

    # ── LOGIC ─────────────────────────────────────────────────────────────────

    def _update_total_preview(self):
        qty  = self.f_qty.value()
        rate = self.f_rate.value()
        gst  = self.f_gst.value()
        sub  = qty * rate
        gst_amt = sub * gst / 100
        total = sub + gst_amt
        self.total_preview.setText(
            f"Subtotal: ₹{sub:,.2f}  +  GST: ₹{gst_amt:,.2f}  =  Total: ₹{total:,.2f}")

    def _on_search(self):
        if not hasattr(self, "_timer"):
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.timeout.connect(self.load_pos)
        self._timer.start(250)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save_po(self):
        if not self.f_supplier.text().strip():
            QMessageBox.warning(self, "Validation", "Supplier name is required!")
            return
        if not self.f_product.text().strip():
            QMessageBox.warning(self, "Validation", "Product name is required!")
            return
        try:
            from datetime import datetime
            d = self.f_delivery.date()
            delivery = datetime(d.year(), d.month(), d.day())
            self.service.add_po(
                supplier_name   = self.f_supplier.text(),
                product_name    = self.f_product.text(),
                quantity        = self.f_qty.value(),
                rate            = self.f_rate.value(),
                gst_percent     = self.f_gst.value(),
                hsn_code        = self.f_hsn.text(),
                unit            = self.f_unit.currentText(),
                supplier_gstin  = self.f_sup_gst.text(),
                supplier_addr   = self.f_sup_addr.text(),
                supplier_mobile = self.f_sup_mobile.text(),
                delivery_date   = delivery,
                remarks         = self.f_remarks.toPlainText(),
            )
            QMessageBox.information(self, "Saved", "✅ Purchase Order saved!")
            self.clear_form()
            self.load_pos()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_po(self):
        if not self.selected_po_id:
            return
        try:
            from datetime import datetime
            d = self.f_delivery.date()
            delivery = datetime(d.year(), d.month(), d.day())
            self.service.update_po(
                po_id           = self.selected_po_id,
                supplier_name   = self.f_supplier.text(),
                product_name    = self.f_product.text(),
                quantity        = self.f_qty.value(),
                rate            = self.f_rate.value(),
                gst_percent     = self.f_gst.value(),
                hsn_code        = self.f_hsn.text(),
                unit            = self.f_unit.currentText(),
                supplier_gstin  = self.f_sup_gst.text(),
                supplier_addr   = self.f_sup_addr.text(),
                supplier_mobile = self.f_sup_mobile.text(),
                delivery_date   = delivery,
                remarks         = self.f_remarks.toPlainText(),
            )
            QMessageBox.information(self, "Updated", "✅ PO updated successfully!")
            self.clear_form()
            self.load_pos()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def print_po(self):
        if not self.selected_po_id:
            return
        try:
            po = self.service.get_po_by_id(self.selected_po_id)
            if not po:
                return
            from app.printing.purchase_order_print import PurchaseOrderPrint
            PurchaseOrderPrint.print_po(po)
        except Exception as e:
            QMessageBox.critical(self, "Print Error", str(e))

    def convert_to_purchase(self):
        if not self.selected_po_id:
            return
        po = self.service.get_po_by_id(self.selected_po_id)
        if not po:
            return
        confirm = QMessageBox.question(
            self, "Convert to Purchase",
            f"Mark {po.po_no} as Received and convert to Purchase?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.convert_to_purchase(po.po_no)
                QMessageBox.information(self, "Converted", "✅ PO converted to Purchase!")
                self.clear_form()
                self.load_pos()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def delete_po(self):
        if not self.selected_po_id:
            return
        po = self.service.get_po_by_id(self.selected_po_id)
        if not po:
            return
        confirm = QMessageBox.question(
            self, "Delete PO",
            f"Delete {po.po_no} permanently?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_po(po.po_no)
                QMessageBox.information(self, "Deleted", "✅ PO deleted.")
                self.clear_form()
                self.load_pos()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # ── LOAD TABLE ────────────────────────────────────────────────────────────

    def load_pos(self):
        try:
            keyword = self.search_input.text().strip()
            pos = (
                self.service.search_pos(keyword)
                if keyword else
                self.service.get_all_pos()
            )
            status_f = self.status_filter.currentText()
            if status_f != "All Status":
                pos = [p for p in pos if p.status == status_f]

            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(pos))

            for row, po in enumerate(pos):
                date_str = (
                    po.po_date.strftime("%d-%m-%Y")
                    if po.po_date else "—"
                )
                total = float(po.total_amount or 0)

                for col, val in enumerate([
                    po.po_no or "—",
                    date_str,
                    po.supplier_name or "—",
                    po.product_name or "—",
                    str(po.quantity or 0),
                    po.unit or "PCS",
                    f"₹{float(po.rate or 0):,.2f}",
                    f"{float(po.gst_percent or 0):.0f}%",
                    f"₹{total:,.2f}",
                    po.status or "Draft",
                ]):
                    item = QTableWidgetItem(val)
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)

                    # Status column colouring
                    if col == 9:
                        color = STATUS_COLORS.get(val, SURFACE_LIGHT)
                        item.setForeground(QColor(color))

                    self.table.setItem(row, col, item)
                self.table.setRowHeight(row, 34)

            self.table.setSortingEnabled(True)
            n = len(pos)
            self.record_count.setText(f"{n} order{'s' if n != 1 else ''}")
            self.po_no_badge.setText(f"PO No:  {self.service.generate_po_no()}")

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    # ── SELECT ROW ────────────────────────────────────────────────────────────

    def select_po(self, row: int, _col: int):
        try:
            keyword  = self.search_input.text().strip()
            pos = (
                self.service.search_pos(keyword)
                if keyword else
                self.service.get_all_pos()
            )
            status_f = self.status_filter.currentText()
            if status_f != "All Status":
                pos = [p for p in pos if p.status == status_f]

            po = pos[row]
            self.selected_po_id = po.po_id

            self.f_supplier.setText(po.supplier_name or "")
            self.f_sup_mobile.setText(po.supplier_mobile or "")
            self.f_sup_gst.setText(po.supplier_gstin or "")
            self.f_sup_addr.setText(po.supplier_addr or "")
            self.f_product.setText(po.product_name or "")
            self.f_hsn.setText(po.hsn_code or "")
            self.f_qty.setValue(int(po.quantity or 1))

            unit_idx = self.f_unit.findText(po.unit or "PCS")
            self.f_unit.setCurrentIndex(unit_idx if unit_idx >= 0 else 0)

            self.f_rate.setValue(float(po.rate or 0))
            self.f_gst.setValue(float(po.gst_percent or 0))

            if po.delivery_date:
                self.f_delivery.setDate(
                    QDate(po.delivery_date.year,
                          po.delivery_date.month,
                          po.delivery_date.day))

            self.f_remarks.setPlainText(po.remarks or "")
            self._update_total_preview()

            received = po.status == "Received"
            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(not received)
            self.btn_delete.setEnabled(not received)
            self.btn_print.setEnabled(True)
            self.btn_convert.setEnabled(not received)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── CLEAR ─────────────────────────────────────────────────────────────────

    def clear_form(self):
        self.selected_po_id = None
        for w in (self.f_supplier, self.f_sup_mobile, self.f_sup_gst,
                  self.f_sup_addr, self.f_product, self.f_hsn):
            w.clear()
        self.f_qty.setValue(1)
        self.f_rate.setValue(0)
        self.f_gst.setValue(0)
        self.f_unit.setCurrentIndex(0)
        self.f_delivery.setDate(QDate.currentDate().addDays(7))
        self.f_remarks.clear()
        self.total_preview.setText("Total: ₹0.00")
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.btn_print.setEnabled(False)
        self.btn_convert.setEnabled(False)
        self.po_no_badge.setText(f"PO No:  {self.service.generate_po_no()}")