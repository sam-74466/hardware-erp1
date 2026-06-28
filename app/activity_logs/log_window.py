from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QMessageBox, QFrame,
    QComboBox, QAbstractItemView
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.activity_logs.log_service import ActivityLogService

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
DANGER        = "#EF4444"

MODULE_COLORS = {
    "Sales":          "#22C55E",
    "Purchase":       "#3B82F6",
    "Quotation":      "#F59E0B",
    "Stock":          "#A855F7",
    "Inventory":      "#A855F7",
    "Products":       "#38BDF8",
    "Customers":      "#34D399",
    "Suppliers":      "#FB923C",
    "Payments":       "#FACC15",
    "Expenses":       "#F87171",
    "CashBook":       "#4ADE80",
    "BankBook":       "#60A5FA",
    "Reports":        "#06B6D4",
    "Settings":       "#94A3B8",
}

ACTION_COLORS = {
    "CREATE": "#22C55E",
    "ADD":    "#22C55E",
    "UPDATE": "#F59E0B",
    "EDIT":   "#F59E0B",
    "DELETE": "#EF4444",
    "REMOVE": "#EF4444",
    "VIEW":   "#38BDF8",
    "PRINT":  "#A78BFA",
    "EXPORT": "#A78BFA",
    "LOGIN":  "#34D399",
    "LOGOUT": "#94A3B8",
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
QLabel#record_count {{
    font-size: 12px;
    color: {TEXT_SUB};
}}
QLabel#status_label {{
    font-size: 11px;
    color: {TEXT_SUB};
    padding: 2px 0px;
}}
QLineEdit#search_bar {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 8px 12px;
    color: {TEXT_MAIN};
    font-size: 13px;
}}
QLineEdit#search_bar:focus {{ border: 1px solid {PRIMARY}; }}
QComboBox {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    color: {TEXT_MAIN};
    min-width: 130px;
}}
QComboBox:focus {{ border: 1px solid {PRIMARY}; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton {{
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#btn_refresh {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    color: {TEXT_SUB};
}}
QPushButton#btn_refresh:hover {{
    background-color: {SURFACE_LIGHT};
    color: {TEXT_MAIN};
}}
QPushButton#btn_clear_logs {{
    background-color: #7f1d1d;
    border: 1px solid {DANGER};
    color: #fca5a5;
}}
QPushButton#btn_clear_logs:hover {{
    background-color: {DANGER};
    color: white;
}}
QFrame#divider {{
    background-color: {SURFACE_LIGHT};
    max-height: 1px;
}}
QTableWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: none;
    gridline-color: transparent;
    font-size: 12px;
    alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{
    padding: 8px 10px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: {PRIMARY};
    color: white;
}}
QHeaderView::section {{
    background-color: {SURFACE_MID};
    color: {TEXT_SUB};
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 9px 10px;
    border: none;
    border-bottom: 1px solid {SURFACE_LIGHT};
}}
QScrollBar:vertical {{
    background: {SURFACE}; width: 6px; border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""

ALL_MODULES = ["All Modules"] + sorted(MODULE_COLORS.keys())


class ActivityLogWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.service = ActivityLogService()

        self.setWindowTitle("Activity Logs — Pawar Hardware ERP")
        self.resize(1200, 700)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        # ── Header ────────────────────────────────────────────────────────
        header = QHBoxLayout()
        title = QLabel("📋  Activity Logs")
        title.setObjectName("page_title")
        self.record_count = QLabel("0 records")
        self.record_count.setObjectName("record_count")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        root.addLayout(header)

        # ── Toolbar ───────────────────────────────────────────────────────
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.search = QLineEdit()
        self.search.setObjectName("search_bar")
        self.search.setPlaceholderText("🔍  Search module, action, reference, details…")
        self.search.textChanged.connect(self._on_search)

        self.module_filter = QComboBox()
        self.module_filter.addItems(ALL_MODULES)
        self.module_filter.currentTextChanged.connect(self._on_filter_change)

        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setObjectName("btn_refresh")
        self.btn_refresh.clicked.connect(self.load_logs)

        self.btn_clear_logs = QPushButton("🗑  Clear All Logs")
        self.btn_clear_logs.setObjectName("btn_clear_logs")
        self.btn_clear_logs.clicked.connect(self._confirm_clear)

        toolbar.addWidget(self.search, stretch=1)
        toolbar.addWidget(self.module_filter)
        toolbar.addWidget(self.btn_refresh)
        toolbar.addWidget(self.btn_clear_logs)
        root.addLayout(toolbar)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFrameShape(QFrame.HLine)
        root.addWidget(divider)

        # ── Table ─────────────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "#", "Date & Time", "Module", "Action", "User", "Reference", "Details"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSortingEnabled(True)

        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed);       self.table.setColumnWidth(0, 44)
        hh.setSectionResizeMode(1, QHeaderView.Fixed);       self.table.setColumnWidth(1, 150)
        hh.setSectionResizeMode(2, QHeaderView.Fixed);       self.table.setColumnWidth(2, 110)
        hh.setSectionResizeMode(3, QHeaderView.Fixed);       self.table.setColumnWidth(3, 90)
        hh.setSectionResizeMode(4, QHeaderView.Fixed);       self.table.setColumnWidth(4, 90)
        hh.setSectionResizeMode(5, QHeaderView.Fixed);       self.table.setColumnWidth(5, 130)
        hh.setSectionResizeMode(6, QHeaderView.Stretch)

        root.addWidget(self.table)

        # ── Status bar ────────────────────────────────────────────────────
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("status_label")
        root.addWidget(self.status_label)

        self.load_logs()

    # ── DATA ──────────────────────────────────────────────────────────────

    def load_logs(self):
        logs = self.service.get_all_logs()
        self.module_filter.setCurrentIndex(0)
        self.search.clear()
        self._fill_table(logs)
        self.status_label.setText("Logs loaded.")

    def _on_search(self):
        if not hasattr(self, "_timer"):
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.timeout.connect(self._apply_filters)
        self._timer.start(250)

    def _on_filter_change(self):
        self._apply_filters()

    def _apply_filters(self):
        keyword = self.search.text().strip()
        module  = self.module_filter.currentText()

        if keyword:
            logs = self.service.search_logs(keyword)
        else:
            logs = self.service.get_all_logs()

        if module != "All Modules":
            logs = [l for l in logs if l.module == module]

        self._fill_table(logs)
        self.status_label.setText(
            f"{len(logs)} result(s)"
            + (f" for '{keyword}'" if keyword else "")
            + (f" in {module}" if module != "All Modules" else "")
        )

    def _fill_table(self, logs):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(logs))

        for row, log in enumerate(logs):
            # Serial
            sno = QTableWidgetItem(str(row + 1))
            sno.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 0, sno)

            # Date
            date_str = (
                log.activity_date.strftime("%d-%m-%Y  %H:%M:%S")
                if log.activity_date else "—"
            )
            d_item = QTableWidgetItem(date_str)
            d_item.setTextAlignment(Qt.AlignCenter)
            d_item.setForeground(QColor(TEXT_SUB))
            self.table.setItem(row, 1, d_item)

            # Module (color badge)
            mod_item = QTableWidgetItem(log.module or "—")
            mod_item.setTextAlignment(Qt.AlignCenter)
            mod_color = MODULE_COLORS.get(log.module, TEXT_SUB)
            mod_item.setForeground(QColor(mod_color))
            self.table.setItem(row, 2, mod_item)

            # Action (color by type)
            action_text = (log.action or "—").upper()
            act_item = QTableWidgetItem(action_text)
            act_item.setTextAlignment(Qt.AlignCenter)
            act_color = next(
                (v for k, v in ACTION_COLORS.items() if k in action_text),
                TEXT_SUB
            )
            act_item.setForeground(QColor(act_color))
            self.table.setItem(row, 3, act_item)

            # User
            user_item = QTableWidgetItem(log.user or "—")
            user_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 4, user_item)

            # Reference
            ref_item = QTableWidgetItem(str(log.reference or "—"))
            ref_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 5, ref_item)

            # Details
            det_item = QTableWidgetItem(str(log.details or "—"))
            self.table.setItem(row, 6, det_item)

            self.table.setRowHeight(row, 36)

        self.table.setSortingEnabled(True)
        n = len(logs)
        self.record_count.setText(f"{n} record{'s' if n != 1 else ''}")

    # ── CLEAR ─────────────────────────────────────────────────────────────

    def _confirm_clear(self):
        reply = QMessageBox.question(
            self, "Clear All Logs",
            "Delete ALL activity logs permanently?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.service.clear_all_logs()
            self.load_logs()
            self.status_label.setText("All logs cleared.")