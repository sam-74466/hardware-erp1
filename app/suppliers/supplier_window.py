from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QSplitter, QScrollArea, QTextEdit,
    QAbstractItemView,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont

from app.suppliers.supplier_service import SupplierService

# ── Colour tokens (matches main_window theme) ─────────────────────────────────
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
QLineEdit, QTextEdit {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: {PRIMARY};
}}
QLineEdit:focus, QTextEdit:focus {{
    border: 1px solid {PRIMARY};
}}
QLineEdit#search_bar {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 8px 12px;
}}
QLineEdit#search_bar:focus {{ border: 1px solid {PRIMARY}; }}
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


class SupplierWindow(QWidget):

    COLUMNS = [
        ("ID",        60),
        ("Name",     180),
        ("Mobile",   110),
        ("Alt Mobile",110),
        ("GST No",   130),
        ("Email",    160),
        ("City",     100),
        ("Balance ₹", 100),
    ]

    def __init__(self):
        super().__init__()
        self.service = SupplierService()
        self.selected_id: int | None = None
        self._search_timer: QTimer | None = None

        self.setWindowTitle("Supplier Management — Pawar Hardware ERP")
        self.resize(1200, 720)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("🏭  Supplier Management")
        title.setObjectName("page_title")
        self.record_count = QLabel("0 suppliers")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        root.addLayout(header)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form_panel())
        splitter.addWidget(self._build_table_panel())
        splitter.setSizes([340, 860])
        root.addWidget(splitter)

        self.load_suppliers()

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

        # Basic Info
        form.addWidget(_lbl("SUPPLIER DETAILS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Supplier Name *"))
        self.f_name = QLineEdit()
        self.f_name.setPlaceholderText("e.g. Rahul Electricals")
        form.addWidget(self.f_name)

        row_mob = QHBoxLayout()
        col_mob = QVBoxLayout()
        col_mob.addWidget(_lbl("Mobile *"))
        self.f_mobile = QLineEdit()
        self.f_mobile.setPlaceholderText("10-digit mobile")
        col_mob.addWidget(self.f_mobile)

        col_alt = QVBoxLayout()
        col_alt.addWidget(_lbl("Alternate Mobile"))
        self.f_alt_mobile = QLineEdit()
        self.f_alt_mobile.setPlaceholderText("Optional")
        col_alt.addWidget(self.f_alt_mobile)

        row_mob.addLayout(col_mob)
        row_mob.addLayout(col_alt)
        form.addLayout(row_mob)

        form.addWidget(_lbl("GST Number"))
        self.f_gst = QLineEdit()
        self.f_gst.setPlaceholderText("e.g. 27AABCU9603R1ZX")
        form.addWidget(self.f_gst)

        form.addWidget(_lbl("Email"))
        self.f_email = QLineEdit()
        self.f_email.setPlaceholderText("supplier@email.com")
        form.addWidget(self.f_email)

        # Address
        form.addWidget(_lbl("ADDRESS", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Address"))
        self.f_address = QTextEdit()
        self.f_address.setFixedHeight(60)
        self.f_address.setPlaceholderText("Street / Area")
        form.addWidget(self.f_address)

        row_loc = QHBoxLayout()
        col_city = QVBoxLayout()
        col_city.addWidget(_lbl("City"))
        self.f_city = QLineEdit()
        self.f_city.setPlaceholderText("e.g. Pune")
        col_city.addWidget(self.f_city)

        col_pin = QVBoxLayout()
        col_pin.addWidget(_lbl("Pincode"))
        self.f_pincode = QLineEdit()
        self.f_pincode.setPlaceholderText("e.g. 411041")
        col_pin.addWidget(self.f_pincode)

        row_loc.addLayout(col_city)
        row_loc.addLayout(col_pin)
        form.addLayout(row_loc)

        # Finance
        form.addWidget(_lbl("FINANCE", "section_label"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Opening Balance (₹)"))
        self.f_balance = QLineEdit()
        self.f_balance.setPlaceholderText("0.00")
        self.f_balance.setText("0")
        form.addWidget(self.f_balance)

        # Notes
        form.addWidget(_lbl("Notes (optional)", "section_label"))
        self.f_notes = QTextEdit()
        self.f_notes.setFixedHeight(55)
        self.f_notes.setPlaceholderText("Any remarks about this supplier…")
        form.addWidget(self.f_notes)

        form.addStretch()
        scroll.setWidget(form_widget)

        # Buttons
        btn_bar = QWidget()
        btn_layout = QVBoxLayout(btn_bar)
        btn_layout.setContentsMargins(14, 8, 14, 0)
        btn_layout.setSpacing(6)

        self.btn_save = QPushButton("💾  Save Supplier")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_supplier)

        self.btn_update = QPushButton("✏️  Update Supplier")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self.update_supplier)

        row_btns = QHBoxLayout()
        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_supplier)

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
        self.search_input.setPlaceholderText("🔍  Search by name, mobile, GST, city…")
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
        return panel

    # ── LOAD ──────────────────────────────────────────────────────────────────

    def load_suppliers(self):
        try:
            keyword   = self.search_input.text().strip() if hasattr(self, "search_input") else ""
            suppliers = (
                self.service.search_suppliers(keyword)
                if keyword
                else self.service.get_all_suppliers()
            )
            self._populate_table(suppliers)
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_table(self, suppliers: list):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(suppliers))

        for row, s in enumerate(suppliers):
            balance = float(s.opening_balance or 0)
            values = [
                str(s.supplier_id),
                s.supplier_name or "",
                s.mobile or "",
                s.alternate_mobile or "",
                s.gst_number or "",
                s.email or "",
                s.city or "",
                f"₹{balance:,.2f}",
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 7 and balance > 0:
                    item.setForeground(QColor(WARNING))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        count = len(suppliers)
        self.record_count.setText(f"{count} supplier{'s' if count != 1 else ''}")

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_suppliers)
        self._search_timer.start(250)

    # ── SELECT ROW ────────────────────────────────────────────────────────────

    def _on_row_click(self, row: int, _col: int):
        try:
            id_item = self.table.item(row, 0)
            if not id_item:
                return
            sid = int(id_item.text())
            self.selected_id = sid
            s = self.service.get_supplier_by_id(sid)
            if not s:
                return

            self.f_name.setText(s.supplier_name or "")
            self.f_mobile.setText(s.mobile or "")
            self.f_alt_mobile.setText(s.alternate_mobile or "")
            self.f_gst.setText(s.gst_number or "")
            self.f_email.setText(s.email or "")
            self.f_address.setPlainText(s.address or "")
            self.f_city.setText(s.city or "")
            self.f_pincode.setText(s.pincode or "")
            self.f_balance.setText(str(s.opening_balance or "0"))
            self.f_notes.setPlainText(s.notes or "")

            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(True)
            self.btn_delete.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _get_form_data(self) -> dict:
        return {
            "supplier_name":    self.f_name.text().strip(),
            "mobile":           self.f_mobile.text().strip(),
            "alternate_mobile": self.f_alt_mobile.text().strip(),
            "gst_number":       self.f_gst.text().strip(),
            "email":            self.f_email.text().strip(),
            "address":          self.f_address.toPlainText().strip(),
            "city":             self.f_city.text().strip(),
            "pincode":          self.f_pincode.text().strip(),
            "opening_balance":  float(self.f_balance.text().strip() or 0),
            "notes":            self.f_notes.toPlainText().strip(),
        }

    def save_supplier(self):
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Supplier name is required!")
            self.f_name.setFocus()
            return
        try:
            self.service.add_supplier(**self._get_form_data())
            QMessageBox.information(self, "Saved", "✅ Supplier saved successfully!")
            self.clear_form()
            self.load_suppliers()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_supplier(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Warning", "Select a supplier from the table first.")
            return
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Supplier name is required!")
            return
        try:
            self.service.update_supplier(supplier_id=self.selected_id, **self._get_form_data())
            QMessageBox.information(self, "Updated", "✅ Supplier updated successfully!")
            self.clear_form()
            self.load_suppliers()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_supplier(self):
        if not self.selected_id:
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this supplier permanently?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_supplier(self.selected_id)
                QMessageBox.information(self, "Deleted", "✅ Supplier deleted.")
                self.clear_form()
                self.load_suppliers()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def clear_form(self):
        self.selected_id = None
        self.f_name.clear()
        self.f_mobile.clear()
        self.f_alt_mobile.clear()
        self.f_gst.clear()
        self.f_email.clear()
        self.f_address.clear()
        self.f_city.clear()
        self.f_pincode.clear()
        self.f_balance.setText("0")
        self.f_notes.clear()
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.f_name.setFocus()