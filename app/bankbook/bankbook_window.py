from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QLineEdit, QComboBox, QMessageBox,
    QDialog, QFormLayout, QDialogButtonBox, QFrame,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont

from app.bankbook.bankbook_service import BankBookService


class StatCard(QFrame):

    def __init__(self, icon: str, label: str, color: str):
        super().__init__()
        self.setFixedHeight(75)
        self.setStyleSheet(f"""
            QFrame {{
                background: {color};
                border-radius: 10px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 8, 16, 8)
        lay.setSpacing(2)

        lbl = QLabel(icon)
        lbl.setStyleSheet("color:white;font-size:11px;letter-spacing:1px;")

        self._val = QLabel("₹0.00")
        self._val.setStyleSheet("color:white;font-size:20px;font-weight:bold;")

        lay.addWidget(lbl)
        lay.addWidget(self._val)

    def set_value(self, amount: float):
        self._val.setText(f"₹{amount:,.2f}")


class EntryDialog(QDialog):

    TYPES = ["Credit", "Debit", "Transfer", "Adjustment", "Other"]

    def __init__(self, parent=None, entry=None):
        super().__init__(parent)
        self.setWindowTitle("Add Entry" if entry is None else "Edit Entry")
        self.setMinimumWidth(440)
        self.setStyleSheet("""
            QDialog { background: #f5f6fa; }
            QLineEdit, QComboBox {
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 4px 8px;
                height: 30px;
                background: white;
            }
            QLabel { font-size: 13px; }
        """)

        form = QFormLayout()
        form.setSpacing(10)
        form.setContentsMargins(16, 16, 16, 8)

        self.type_combo = QComboBox()
        self.type_combo.addItems(self.TYPES)

        self.category_edit  = QLineEdit()
        self.reference_edit = QLineEdit()
        self.bank_in_edit   = QLineEdit("0")
        self.bank_out_edit  = QLineEdit("0")
        self.remarks_edit   = QLineEdit()

        self.category_edit.setPlaceholderText("e.g. Sales, Purchase, Salary")
        self.reference_edit.setPlaceholderText("e.g. INV-001, CHQ-123")
        self.remarks_edit.setPlaceholderText("Optional notes")

        form.addRow("Transaction Type :", self.type_combo)
        form.addRow("Category :",         self.category_edit)
        form.addRow("Reference No :",     self.reference_edit)
        form.addRow("Bank In (₹) :",      self.bank_in_edit)
        form.addRow("Bank Out (₹) :",     self.bank_out_edit)
        form.addRow("Remarks :",          self.remarks_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        buttons.setStyleSheet("""
            QPushButton {
                min-width: 80px;
                height: 32px;
                border-radius: 5px;
                font-weight: bold;
            }
        """)

        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addSpacing(8)
        lay.addWidget(buttons)
        lay.setContentsMargins(0, 0, 0, 16)

        if entry:
            idx = self.type_combo.findText(entry.transaction_type or "")
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.category_edit.setText(entry.category or "")
            self.reference_edit.setText(entry.reference_no or "")
            self.bank_in_edit.setText(str(entry.bank_in or 0))
            self.bank_out_edit.setText(str(entry.bank_out or 0))
            self.remarks_edit.setText(entry.remarks or "")

    def _validate(self):
        try:
            float(self.bank_in_edit.text())
            float(self.bank_out_edit.text())
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Bank In / Bank Out must be numeric values.")
            return
        self.accept()

    def get_data(self):
        return {
            "transaction_type": self.type_combo.currentText(),
            "category":         self.category_edit.text().strip(),
            "reference_no":     self.reference_edit.text().strip(),
            "bank_in":          float(self.bank_in_edit.text()),
            "bank_out":         float(self.bank_out_edit.text()),
            "remarks":          self.remarks_edit.text().strip(),
        }


class BankBookWindow(QWidget):

    HEADERS = ["#", "Date", "Type", "Category", "Ref No", "Bank In ₹", "Bank Out ₹", "Remarks"]
    COL_WIDTHS = [45, 135, 95, 155, 115, 115, 115, 200]

    def __init__(self):
        super().__init__()
        self.service = BankBookService()
        self._entries = []

        self.setWindowTitle("🏦 Bank Book")
        self.resize(1350, 780)
        self.setStyleSheet("background:#f0f2f5; font-family: 'Segoe UI';")

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        # ── Title ──────────────────────────────────────────────────────
        title = QLabel("🏦  Bank Book")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setStyleSheet("color:#2c3e50;")
        root.addWidget(title)

        # ── Stat Cards ─────────────────────────────────────────────────
        self.card_in  = StatCard("💰  TOTAL BANK IN",  "Bank In",  "#27ae60")
        self.card_out = StatCard("💸  TOTAL BANK OUT", "Bank Out", "#e74c3c")
        self.card_bal = StatCard("📊  BALANCE",        "Balance",  "#2980b9")

        cards = QHBoxLayout()
        cards.setSpacing(14)
        for c in (self.card_in, self.card_out, self.card_bal):
            cards.addWidget(c)
        root.addLayout(cards)

        # ── Toolbar ────────────────────────────────────────────────────
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍  Search category / ref no / remarks…")
        self.search_box.setFixedHeight(36)
        self.search_box.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ccc;
                border-radius: 6px;
                padding: 0 12px;
                background: white;
                font-size: 13px;
            }
        """)
        self.search_box.textChanged.connect(self._on_search)

        self.filter_combo = QComboBox()
        self.filter_combo.setFixedHeight(36)
        self.filter_combo.setMinimumWidth(140)
        self.filter_combo.addItems(["All Types", "Credit", "Debit", "Transfer", "Adjustment", "Other"])
        self.filter_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #ccc;
                border-radius: 6px;
                padding: 0 10px;
                background: white;
                font-size: 13px;
            }
        """)
        self.filter_combo.currentTextChanged.connect(self._on_filter)

        btn_add     = self._btn("➕  Add",     "#27ae60", self._add_entry)
        btn_edit    = self._btn("✏️  Edit",    "#f39c12", self._edit_entry)
        btn_delete  = self._btn("🗑  Delete",  "#e74c3c", self._delete_entry)
        btn_refresh = self._btn("🔄  Refresh", "#7f8c8d", self.load_entries)

        toolbar.addWidget(self.search_box, stretch=3)
        toolbar.addWidget(self.filter_combo)
        toolbar.addStretch()
        toolbar.addWidget(btn_add)
        toolbar.addWidget(btn_edit)
        toolbar.addWidget(btn_delete)
        toolbar.addWidget(btn_refresh)
        root.addLayout(toolbar)

        # ── Table ──────────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #dde1e7;
                border-radius: 8px;
                font-size: 13px;
                gridline-color: #eef0f3;
            }
            QHeaderView::section {
                background: #2c3e50;
                color: white;
                font-weight: bold;
                font-size: 13px;
                padding: 8px 4px;
                border: none;
                border-right: 1px solid #3d5166;
            }
            QTableWidget::item {
                padding: 6px 8px;
            }
            QTableWidget::item:selected {
                background: #d6eaf8;
                color: #1a252f;
            }
            QTableWidget::item:alternate {
                background: #f9fafb;
            }
        """)

        for col, w in enumerate(self.COL_WIDTHS):
            self.table.setColumnWidth(col, w)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setDefaultSectionSize(34)

        root.addWidget(self.table)

        # ── Status bar ─────────────────────────────────────────────────
        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color:#7f8c8d;font-size:12px;")
        root.addWidget(self.status_lbl)

        self.load_entries()

    # ── Helpers ────────────────────────────────────────────────────────────────
    @staticmethod
    def _btn(text, color, slot):
        b = QPushButton(text)
        b.setFixedHeight(36)
        b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(f"""
            QPushButton {{
                background: {color};
                color: white;
                border-radius: 6px;
                padding: 0 16px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background: {color}cc;
            }}
            QPushButton:pressed {{
                background: {color}99;
            }}
        """)
        b.clicked.connect(slot)
        return b

    def _selected_entry(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._entries):
            return None
        return self._entries[row]

    def _populate_table(self, entries):
        self.table.setRowCount(len(entries))
        for row, e in enumerate(entries):
            date_str = (
                e.entry_date.strftime("%d-%m-%Y  %H:%M")
                if e.entry_date else ""
            )
            bank_in  = float(e.bank_in  or 0)
            bank_out = float(e.bank_out or 0)

            values = [
                str(e.bankbook_id),
                date_str,
                e.transaction_type or "",
                e.category or "",
                e.reference_no or "",
                f"₹{bank_in:,.2f}",
                f"₹{bank_out:,.2f}",
                e.remarks or "",
            ]

            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 5 and bank_in > 0:
                    item.setForeground(QColor("#1e8449"))
                    item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                if col == 6 and bank_out > 0:
                    item.setForeground(QColor("#c0392b"))
                    item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(row, col, item)

        self.status_lbl.setText(f"  {len(entries)} record(s) found")

    def _update_cards(self):
        total_in, total_out, balance = self.service.get_balance()
        self.card_in.set_value(total_in)
        self.card_out.set_value(total_out)
        self.card_bal.set_value(balance)

    # ── Load / Search / Filter ─────────────────────────────────────────────────
    def load_entries(self):
        self.search_box.blockSignals(True)
        self.search_box.clear()
        self.search_box.blockSignals(False)
        self.filter_combo.blockSignals(True)
        self.filter_combo.setCurrentIndex(0)
        self.filter_combo.blockSignals(False)
        self._entries = self.service.get_all_entries()
        self._populate_table(self._entries)
        self._update_cards()

    def _on_search(self, text):
        text = text.strip()
        if not text:
            self._entries = self.service.get_all_entries()
        else:
            self._entries = self.service.search_entries(text)
        self._populate_table(self._entries)

    def _on_filter(self, type_text):
        if type_text == "All Types":
            self._entries = self.service.get_all_entries()
        else:
            self._entries = self.service.get_entries_by_type(type_text)
        self._populate_table(self._entries)

    # ── CRUD ───────────────────────────────────────────────────────────────────
    def _add_entry(self):
        dlg = EntryDialog(self)
        if dlg.exec() == QDialog.Accepted:
            self.service.add_entry(**dlg.get_data())
            self.load_entries()

    def _edit_entry(self):
        entry = self._selected_entry()
        if not entry:
            QMessageBox.information(self, "No Selection", "Please select a row to edit.")
            return
        dlg = EntryDialog(self, entry=entry)
        if dlg.exec() == QDialog.Accepted:
            self.service.update_entry(entry.bankbook_id, **dlg.get_data())
            self.load_entries()

    def _delete_entry(self):
        entry = self._selected_entry()
        if not entry:
            QMessageBox.information(self, "No Selection", "Please select a row to delete.")
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete entry #{entry.bankbook_id} — {entry.category}?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            self.service.delete_entry(entry.bankbook_id)
            self.load_entries()