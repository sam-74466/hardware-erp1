from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QComboBox, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from app.sales.sale_service import SaleService

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
TEXT_ACCENT   = "#38BDF8"
SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"
ORANGE        = "#F97316"

RANK_COLORS = [
    "#FFD700",  # 1st — gold
    "#C0C0C0",  # 2nd — silver
    "#CD7F32",  # 3rd — bronze
]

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
QFrame#stat_card {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
}}
QLabel#stat_value {{
    font-size: 18px;
    font-weight: bold;
}}
QLabel#stat_key {{
    font-size: 10px;
    color: {TEXT_SUB};
    letter-spacing: 1px;
}}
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
QPushButton#btn_refresh {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 8px 16px;
    color: {TEXT_SUB};
    font-size: 13px;
}}
QPushButton#btn_refresh:hover {{
    background-color: {SURFACE_LIGHT};
    color: {TEXT_MAIN};
}}
QTableWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: none;
    gridline-color: {SURFACE_LIGHT};
    font-size: 12px;
    alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{ padding: 8px 10px; border: none; }}
QTableWidget::item:selected {{ background-color: {PRIMARY}; color: white; }}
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


def _stat_card(label: str, color: str) -> tuple[QFrame, QLabel]:
    card = QFrame()
    card.setObjectName("stat_card")
    inner = QVBoxLayout(card)
    inner.setContentsMargins(14, 10, 14, 10)
    inner.setSpacing(2)
    val = QLabel("—")
    val.setObjectName("stat_value")
    val.setStyleSheet(f"color: {color};")
    key = QLabel(label.upper())
    key.setObjectName("stat_key")
    inner.addWidget(val)
    inner.addWidget(key)
    return card, val


class FastMovingWindow(QWidget):

    LIMIT_OPTIONS = ["Top 10", "Top 20", "Top 50", "All"]

    def __init__(self):
        super().__init__()
        self.service = SaleService()

        self.setWindowTitle("Fast Moving Items — Pawar Hardware ERP")
        self.resize(1000, 680)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        # ── Header ────────────────────────────────────────────────────────
        header = QHBoxLayout()
        title = QLabel("🚀  Fast Moving Products")
        title.setObjectName("page_title")

        self.limit_combo = QComboBox()
        self.limit_combo.addItems(self.LIMIT_OPTIONS)
        self.limit_combo.currentTextChanged.connect(self.load_data)

        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setObjectName("btn_refresh")
        self.btn_refresh.clicked.connect(self.load_data)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.limit_combo)
        header.addWidget(self.btn_refresh)
        root.addLayout(header)

        # ── Stat cards ────────────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(10)
        card_p, self.lbl_products = _stat_card("Total Products",   TEXT_ACCENT)
        card_q, self.lbl_qty      = _stat_card("Units Sold",       SUCCESS)
        card_s, self.lbl_sales    = _stat_card("Total Sales (₹)",  WARNING)
        card_a, self.lbl_avg      = _stat_card("Avg per Product",  ORANGE)
        for c in (card_p, card_q, card_s, card_a):
            stats.addWidget(c)
        root.addLayout(stats)

        # ── Table ─────────────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Rank", "Product", "Qty Sold", "Sales (₹)", "Share %"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(False)

        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed);      self.table.setColumnWidth(0, 60)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Fixed);      self.table.setColumnWidth(2, 100)
        hh.setSectionResizeMode(3, QHeaderView.Fixed);      self.table.setColumnWidth(3, 120)
        hh.setSectionResizeMode(4, QHeaderView.Fixed);      self.table.setColumnWidth(4, 90)

        root.addWidget(self.table)

        self.load_data()

    # ── DATA ──────────────────────────────────────────────────────────────

    def load_data(self):
        try:
            items = self.service.get_fast_moving_items()

            # Apply limit
            limit_text = self.limit_combo.currentText()
            if limit_text != "All":
                n = int(limit_text.split()[1])
                items = items[:n]

            total_qty   = sum(int(i.qty   or 0) for i in items)
            total_sales = sum(float(i.sales or 0) for i in items)
            avg_sales   = total_sales / len(items) if items else 0

            self.lbl_products.setText(str(len(items)))
            self.lbl_qty.setText(f"{total_qty:,}")
            self.lbl_sales.setText(f"₹{total_sales:,.2f}")
            self.lbl_avg.setText(f"₹{avg_sales:,.2f}")

            self.table.setRowCount(len(items))

            for row, item in enumerate(items):
                qty   = int(float(item.qty   or 0))
                sales = float(item.sales or 0)
                share = (sales / total_sales * 100) if total_sales else 0

                # Rank
                rank_item = QTableWidgetItem(str(row + 1))
                rank_item.setTextAlignment(Qt.AlignCenter)
                if row < 3:
                    rank_item.setForeground(QColor(RANK_COLORS[row]))
                    rank_item.setFont(_bold_font())
                self.table.setItem(row, 0, rank_item)

                # Product
                prod_item = QTableWidgetItem(str(item.product_name or "—"))
                if row < 3:
                    prod_item.setForeground(QColor(RANK_COLORS[row]))
                self.table.setItem(row, 1, prod_item)

                # Qty
                qty_item = QTableWidgetItem(f"{qty:,}")
                qty_item.setTextAlignment(Qt.AlignCenter)
                qty_item.setForeground(QColor(TEXT_ACCENT))
                self.table.setItem(row, 2, qty_item)

                # Sales
                sales_item = QTableWidgetItem(f"₹{sales:,.2f}")
                sales_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                sales_item.setForeground(QColor(SUCCESS))
                self.table.setItem(row, 3, sales_item)

                # Share %
                share_item = QTableWidgetItem(f"{share:.1f}%")
                share_item.setTextAlignment(Qt.AlignCenter)
                share_color = (
                    SUCCESS if share >= 10 else
                    WARNING if share >= 5  else
                    TEXT_SUB
                )
                share_item.setForeground(QColor(share_color))
                self.table.setItem(row, 4, share_item)

                self.table.setRowHeight(row, 38)

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Load Error", str(e))


def _bold_font():
    from PySide6.QtGui import QFont
    f = QFont()
    f.setBold(True)
    return f