from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QAbstractItemView, QSpinBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.loyalty.loyalty_service import LoyaltyService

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
GOLD          = "#F59E0B"
PURPLE        = "#A78BFA"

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
QLabel#section_label {{
    font-size: 10px; font-weight: bold; color: {TEXT_SUB};
    letter-spacing: 2px; padding-top: 8px;
}}
QLabel#field_label {{
    font-size: 12px; color: {TEXT_SUB}; padding-top: 4px;
}}
QLabel#stat_value {{
    font-size: 20px; font-weight: bold;
}}
QLineEdit, QSpinBox {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
}}
QLineEdit:focus, QSpinBox:focus {{
    border: 1px solid {PRIMARY};
}}
QPushButton {{
    border-radius: 6px; padding: 9px 18px;
    font-size: 13px; font-weight: 500;
}}
QPushButton#btn_add {{
    background-color: {PRIMARY}; color: white; border: none;
}}
QPushButton#btn_add:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_redeem {{
    background-color: #7c3aed; color: white; border: none;
}}
QPushButton#btn_redeem:hover {{ background-color: #6d28d9; }}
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
QFrame#stat_card {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 10px;
}}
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


class StatCard(QFrame):
    def __init__(self, icon: str, label: str, color: str):
        super().__init__()
        self.setObjectName("stat_card")
        self.setFixedHeight(80)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(2)
        lbl = QLabel(f"{icon}  {label.upper()}")
        lbl.setStyleSheet(f"color: {TEXT_SUB}; font-size: 10px; letter-spacing: 1px;")
        self._val = QLabel("—")
        self._val.setObjectName("stat_value")
        self._val.setStyleSheet(f"color: {color}; font-size: 20px; font-weight: bold;")
        lay.addWidget(lbl)
        lay.addWidget(self._val)

    def set_value(self, v: str):
        self._val.setText(v)


class LoyaltyWindow(QWidget):

    COLUMNS = [
        ("Rank",          55),
        ("Customer",     180),
        ("Mobile",       120),
        ("Points",        90),
        ("Earned",        90),
        ("Redeemed",      90),
        ("Tier",          80),
    ]

    TIERS = [
        (5000, "🏆 Platinum", "#E5E4E2"),
        (2000, "🥇 Gold",     GOLD),
        (500,  "🥈 Silver",   "#94A3B8"),
        (0,    "🥉 Bronze",   "#CD7F32"),
    ]

    def __init__(self):
        super().__init__()
        self.service = LoyaltyService()
        self._search_timer: QTimer | None = None
        self.selected_id: int | None = None

        self.setWindowTitle("Loyalty Program — Pawar Hardware ERP")
        self.resize(1100, 700)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(14)

        # Header
        header = QHBoxLayout()
        title = QLabel("🎁  Loyalty Program")
        title.setObjectName("page_title")
        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        root.addLayout(header)

        # Stat cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.card_customers = StatCard("👥", "Total Customers", TEXT_ACCENT)
        self.card_balance   = StatCard("⭐", "Total Points Balance", GOLD)
        self.card_issued    = StatCard("📈", "Total Points Issued", SUCCESS)
        for c in (self.card_customers, self.card_balance, self.card_issued):
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        root.addWidget(_divider())

        # Quick actions
        actions = QHBoxLayout()
        actions.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search by customer name or mobile…")
        self.search_input.textChanged.connect(self._on_search)

        actions.addWidget(self.search_input, stretch=3)
        actions.addStretch()

        self.btn_add    = self._btn("➕  Add Points",    PRIMARY,   self._add_points_dialog)
        self.btn_redeem = self._btn("🎟  Redeem Points", "#7c3aed", self._redeem_points_dialog)
        self.btn_delete = self._btn("🗑  Remove",        "#7f1d1d", self._delete_selected)
        self.btn_refresh= self._btn("🔄  Refresh",       "#475569", self.load_data)

        self.btn_add.setObjectName("btn_add")
        self.btn_redeem.setObjectName("btn_redeem")
        self.btn_delete.setObjectName("btn_delete")

        for b in (self.btn_add, self.btn_redeem, self.btn_delete, self.btn_refresh):
            actions.addWidget(b)

        root.addLayout(actions)

        # Table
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

        root.addWidget(self.table)

        # Tier legend
        legend = QHBoxLayout()
        legend.addWidget(QLabel("  Tiers:"))
        for _, name, color in self.TIERS:
            lbl = QLabel(name)
            lbl.setStyleSheet(f"color: {color}; font-size: 12px; padding: 0 10px;")
            legend.addWidget(lbl)
        legend.addStretch()
        root.addLayout(legend)

        self.load_data()

    @staticmethod
    def _btn(text: str, color: str, slot) -> QPushButton:
        b = QPushButton(text)
        b.setFixedHeight(36)
        b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(f"""
            QPushButton {{
                background: {color}; color: white;
                border-radius: 6px; padding: 0 14px;
                font-weight: bold; font-size: 13px;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
        """)
        b.clicked.connect(slot)
        return b

    def _tier(self, points: float) -> tuple:
        for threshold, name, color in self.TIERS:
            if points >= threshold:
                return name, color
        return "🥉 Bronze", "#CD7F32"

    # ── LOAD ──────────────────────────────────────────────────────────────────

    def load_data(self):
        try:
            kw = self.search_input.text().strip()
            items = self.service.search(kw) if kw else self.service.get_all()
            self._populate_table(items)
            self._update_stats()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    def _populate_table(self, items: list):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(items))

        for row, item in enumerate(items):
            pts      = float(item.points or 0)
            earned   = float(item.total_earned or 0)
            redeemed = float(item.total_redeemed or 0)
            tier_name, tier_color = self._tier(pts)

            values = [
                str(row + 1),
                item.customer_name or "",
                item.mobile or "—",
                f"{pts:,.0f}",
                f"{earned:,.0f}",
                f"{redeemed:,.0f}",
                tier_name,
            ]
            for col, val in enumerate(values):
                cell = QTableWidgetItem(val)
                cell.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 3:
                    cell.setForeground(QColor(GOLD))
                if col == 6:
                    cell.setForeground(QColor(tier_color))
                self.table.setItem(row, col, cell)
            self.table.setRowHeight(row, 36)

        self.table.setSortingEnabled(True)
        count = len(items)
        self.record_count.setText(f"{count} customer{'s' if count != 1 else ''}")

    def _update_stats(self):
        try:
            all_items = self.service.get_all()
            self.card_customers.set_value(str(len(all_items)))
            self.card_balance.set_value(f"{self.service.get_total_points_balance():,.0f} pts")
            self.card_issued.set_value(f"{self.service.get_total_points_issued():,.0f} pts")
        except Exception:
            pass

    def _on_search(self):
        if self._search_timer is None:
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_data)
        self._search_timer.start(250)

    def _on_row_click(self, row: int, _col: int):
        pass

    # ── ACTIONS ───────────────────────────────────────────────────────────────

    def _add_points_dialog(self):
        dlg = _PointsDialog(self, mode="add")
        if dlg.exec():
            name, pts, mobile = dlg.get_data()
            try:
                self.service.add_points(name, pts, mobile)
                QMessageBox.information(
                    self, "Done",
                    f"✅ Added {pts} points to {name}"
                )
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _redeem_points_dialog(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a customer row first.")
            return
        customer_name = self.table.item(row, 1).text()
        current_pts   = self.table.item(row, 3).text().replace(",", "")

        dlg = _PointsDialog(self, mode="redeem", customer=customer_name)
        if dlg.exec():
            _, pts, _ = dlg.get_data()
            try:
                self.service.redeem_points(customer_name, pts)
                QMessageBox.information(
                    self, "Done",
                    f"✅ Redeemed {pts} points from {customer_name}\n"
                    f"Previous balance: {current_pts} pts"
                )
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a customer to remove.")
            return
        name = self.table.item(row, 1).text()
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Remove {name} from the loyalty program?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                items = self.service.search(name)
                if items:
                    self.service.delete(items[0].loyalty_id)
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))


# ── Points Dialog ─────────────────────────────────────────────────────────────

from PySide6.QtWidgets import QDialog, QFormLayout, QDialogButtonBox


class _PointsDialog(QDialog):

    def __init__(self, parent=None, mode: str = "add", customer: str = ""):
        super().__init__(parent)
        self.setWindowTitle("Add Points" if mode == "add" else f"Redeem Points — {customer}")
        self.setMinimumWidth(360)
        self.setStyleSheet(f"""
            QDialog {{ background: {SURFACE_MID}; color: {TEXT_MAIN}; }}
            QLabel  {{ color: {TEXT_SUB}; font-size: 12px; }}
            QLineEdit, QSpinBox {{
                background: {SURFACE}; color: {TEXT_MAIN};
                border: 1px solid {SURFACE_LIGHT};
                border-radius: 6px; padding: 7px 10px;
            }}
        """)

        form = QFormLayout()
        form.setSpacing(10)
        form.setContentsMargins(16, 16, 16, 8)

        self.f_customer = QLineEdit(customer)
        self.f_customer.setPlaceholderText("Customer name")
        self.f_customer.setReadOnly(mode == "redeem")

        self.f_mobile = QLineEdit()
        self.f_mobile.setPlaceholderText("Optional")

        self.f_points = QSpinBox()
        self.f_points.setRange(1, 99999)
        self.f_points.setValue(100)

        form.addRow("Customer Name:", self.f_customer)
        if mode == "add":
            form.addRow("Mobile:", self.f_mobile)
        form.addRow("Points:", self.f_points)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)

        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addSpacing(8)
        lay.addWidget(buttons)

    def _validate(self):
        if not self.f_customer.text().strip():
            QMessageBox.warning(self, "Required", "Customer name is required.")
            return
        self.accept()

    def get_data(self) -> tuple:
        return (
            self.f_customer.text().strip(),
            self.f_points.value(),
            self.f_mobile.text().strip(),
        )