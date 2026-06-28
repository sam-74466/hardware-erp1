from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QTabWidget, QDateEdit, QAbstractItemView, QSizePolicy
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QFont

from app.reports.report_service import ReportService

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
PURPLE        = "#A78BFA"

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
QTabWidget::pane {{
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
    background-color: {SURFACE};
    top: -1px;
}}
QTabBar::tab {{
    background-color: {SURFACE_MID};
    color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    padding: 8px 18px;
    font-size: 12px;
    margin-right: 3px;
}}
QTabBar::tab:selected {{
    background-color: {PRIMARY};
    color: white;
    border-color: {PRIMARY};
}}
QTabBar::tab:hover:!selected {{
    background-color: {SURFACE_LIGHT};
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
QLabel#section_header {{
    font-size: 11px;
    font-weight: bold;
    color: {TEXT_SUB};
    letter-spacing: 2px;
    padding: 6px 0px 2px 0px;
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
QPushButton#btn_primary {{
    background-color: {PRIMARY};
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    color: white;
    font-size: 13px;
}}
QPushButton#btn_primary:hover {{ background-color: #1D4ED8; }}
QDateEdit {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    color: {TEXT_MAIN};
}}
QDateEdit:focus {{ border: 1px solid {PRIMARY}; }}
QDateEdit::drop-down {{ border: none; padding-right: 6px; }}
QTableWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: none;
    gridline-color: {SURFACE_LIGHT};
    font-size: 12px;
    alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{ padding: 7px 10px; border: none; }}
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


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return f


def _make_table(headers: list[str], col_widths: list[int | None] = None) -> QTableWidget:
    t = QTableWidget()
    t.setColumnCount(len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setAlternatingRowColors(True)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.verticalHeader().setVisible(False)
    t.setSortingEnabled(True)
    hh = t.horizontalHeader()
    for i, w in enumerate(col_widths or []):
        if w is None:
            hh.setSectionResizeMode(i, QHeaderView.Stretch)
        else:
            hh.setSectionResizeMode(i, QHeaderView.Fixed)
            t.setColumnWidth(i, w)
    return t


def _cell(text: str, align=Qt.AlignVCenter | Qt.AlignLeft,
          color: str | None = None, bold: bool = False) -> QTableWidgetItem:
    item = QTableWidgetItem(text)
    item.setTextAlignment(align)
    if color:
        item.setForeground(QColor(color))
    if bold:
        f = QFont()
        f.setBold(True)
        item.setFont(f)
    return item


class ReportWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.service = ReportService()

        self.setWindowTitle("Reports — Pawar Hardware ERP")
        self.resize(1100, 700)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ── Header ────────────────────────────────────────────────────────
        header = QHBoxLayout()
        title = QLabel("📈  Reports")
        title.setObjectName("page_title")
        btn_refresh = QPushButton("🔄  Refresh All")
        btn_refresh.setObjectName("btn_refresh")
        btn_refresh.clicked.connect(self.refresh_all)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_refresh)
        root.addLayout(header)

        # ── Tabs ──────────────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_overview_tab(),    "📊  Overview")
        self.tabs.addTab(self._build_period_tab(),      "📅  By Period")
        self.tabs.addTab(self._build_customers_tab(),   "👥  Top Customers")
        self.tabs.addTab(self._build_expenses_tab(),    "💸  Expenses")
        self.tabs.addTab(self._build_lowstock_tab(),    "⚠️  Low Stock")
        root.addWidget(self.tabs)

        self.refresh_all()

    # ── OVERVIEW TAB ──────────────────────────────────────────────────────────

    def _build_overview_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Row 1 — counts
        r1 = QHBoxLayout(); r1.setSpacing(10)
        c, self.lbl_products  = _stat_card("Products",  TEXT_ACCENT)
        r1.addWidget(c)
        c, self.lbl_customers = _stat_card("Customers", SUCCESS)
        r1.addWidget(c)
        c, self.lbl_suppliers = _stat_card("Suppliers", PURPLE)
        r1.addWidget(c)
        layout.addLayout(r1)

        layout.addWidget(_divider())

        # Row 2 — financials
        r2 = QHBoxLayout(); r2.setSpacing(10)
        c, self.lbl_sales    = _stat_card("Total Sales",    SUCCESS)
        r2.addWidget(c)
        c, self.lbl_purchase = _stat_card("Total Purchase", DANGER)
        r2.addWidget(c)
        c, self.lbl_expense  = _stat_card("Total Expense",  WARNING)
        r2.addWidget(c)
        layout.addLayout(r2)

        # Row 3 — balances
        r3 = QHBoxLayout(); r3.setSpacing(10)
        c, self.lbl_cash    = _stat_card("Cash Balance", TEXT_ACCENT)
        r3.addWidget(c)
        c, self.lbl_bank    = _stat_card("Bank Balance", TEXT_ACCENT)
        r3.addWidget(c)
        c, self.lbl_profit  = _stat_card("Net Profit",   SUCCESS)
        r3.addWidget(c)
        layout.addLayout(r3)

        layout.addStretch()
        return w

    # ── PERIOD TAB ────────────────────────────────────────────────────────────

    def _build_period_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # Date range row
        date_row = QHBoxLayout()
        date_row.addWidget(QLabel("From:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_from.setDisplayFormat("dd-MM-yyyy")
        date_row.addWidget(self.date_from)

        date_row.addWidget(QLabel("To:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setDisplayFormat("dd-MM-yyyy")
        date_row.addWidget(self.date_to)

        btn_apply = QPushButton("Apply")
        btn_apply.setObjectName("btn_primary")
        btn_apply.clicked.connect(self.load_period)
        date_row.addWidget(btn_apply)

        # Quick range buttons
        for label, days in [("Today", 0), ("7 Days", 7), ("30 Days", 30), ("90 Days", 90)]:
            b = QPushButton(label)
            b.setObjectName("btn_refresh")
            b.clicked.connect(lambda _, d=days: self._set_quick_range(d))
            date_row.addWidget(b)

        date_row.addStretch()
        layout.addLayout(date_row)
        layout.addWidget(_divider())

        # Period stat cards
        pr = QHBoxLayout(); pr.setSpacing(10)
        c, self.p_sales    = _stat_card("Sales",    SUCCESS)
        pr.addWidget(c)
        c, self.p_purchase = _stat_card("Purchase", DANGER)
        pr.addWidget(c)
        c, self.p_expense  = _stat_card("Expense",  WARNING)
        pr.addWidget(c)
        c, self.p_profit   = _stat_card("Profit",   TEXT_ACCENT)
        pr.addWidget(c)
        layout.addLayout(pr)

        pr2 = QHBoxLayout(); pr2.setSpacing(10)
        c, self.p_cash  = _stat_card("Cash In/Out", ORANGE)
        pr2.addWidget(c)
        c, self.p_bank  = _stat_card("Bank In/Out", PURPLE)
        pr2.addWidget(c)
        c, self.p_sales_count = _stat_card("Sale Orders",  TEXT_ACCENT)
        pr2.addWidget(c)
        c, self.p_pur_count   = _stat_card("Purchases",    TEXT_ACCENT)
        pr2.addWidget(c)
        layout.addLayout(pr2)

        layout.addStretch()
        return w

    def _set_quick_range(self, days: int):
        today = QDate.currentDate()
        self.date_from.setDate(today if days == 0 else today.addDays(-days))
        self.date_to.setDate(today)
        self.load_period()

    # ── TOP CUSTOMERS TAB ─────────────────────────────────────────────────────

    def _build_customers_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        self.cust_table = _make_table(
            ["Rank", "Customer", "Total Purchases (₹)", "Share %"],
            [60, None, 180, 90]
        )
        layout.addWidget(self.cust_table)
        return w

    # ── EXPENSES TAB ──────────────────────────────────────────────────────────

    def _build_expenses_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        self.exp_table = _make_table(
            ["Category", "Total Amount (₹)", "Share %"],
            [None, 180, 90]
        )
        layout.addWidget(self.exp_table)
        return w

    # ── LOW STOCK TAB ─────────────────────────────────────────────────────────

    def _build_lowstock_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        self.stock_table = _make_table(
            ["Product", "Category", "Brand", "Stock", "Min Alert", "Status"],
            [None, 120, 100, 70, 80, 90]
        )
        layout.addWidget(self.stock_table)
        return w

    # ── LOAD METHODS ──────────────────────────────────────────────────────────

    def refresh_all(self):
        self.load_overview()
        self.load_period()
        self.load_customers()
        self.load_expenses()
        self.load_low_stock()

    def load_overview(self):
        try:
            d = self.service.get_dashboard_data()
            self.lbl_products.setText(str(d["products"]))
            self.lbl_customers.setText(str(d["customers"]))
            self.lbl_suppliers.setText(str(d["suppliers"]))
            self.lbl_sales.setText(f"₹{d['sales']:,.2f}")
            self.lbl_purchase.setText(f"₹{d['purchase']:,.2f}")
            self.lbl_expense.setText(f"₹{d['expense']:,.2f}")
            self.lbl_cash.setText(f"₹{d['cash']:,.2f}")
            self.lbl_bank.setText(f"₹{d['bank']:,.2f}")
            profit = d["profit"]
            self.lbl_profit.setText(f"₹{profit:,.2f}")
            color = SUCCESS if profit >= 0 else DANGER
            self.lbl_profit.setStyleSheet(
                f"color: {color}; font-size: 18px; font-weight: bold;")
        except Exception as e:
            print(f"Overview load error: {e}")

    def load_period(self):
        try:
            qf = self.date_from.date()
            qt = self.date_to.date()
            from datetime import date
            from_date = date(qf.year(), qf.month(), qf.day())
            to_date   = date(qt.year(), qt.month(), qt.day())
            d = self.service.get_dashboard_data_for_period(from_date, to_date)

            self.p_sales.setText(f"₹{d['sales']:,.2f}")
            self.p_purchase.setText(f"₹{d['purchase']:,.2f}")
            self.p_expense.setText(f"₹{d['expense']:,.2f}")
            self.p_cash.setText(f"₹{d['cash']:,.2f}")
            self.p_bank.setText(f"₹{d['bank']:,.2f}")
            self.p_sales_count.setText(str(d["sale_count"]))
            self.p_pur_count.setText(str(d["purchase_count"]))
            profit = d["profit"]
            self.p_profit.setText(f"₹{profit:,.2f}")
            color = SUCCESS if profit >= 0 else DANGER
            self.p_profit.setStyleSheet(
                f"color: {color}; font-size: 18px; font-weight: bold;")
        except Exception as e:
            print(f"Period load error: {e}")

    def load_customers(self):
        try:
            customers = self.service.get_top_customers(limit=20)
            total = sum(c["total"] for c in customers)
            self.cust_table.setSortingEnabled(False)
            self.cust_table.setRowCount(len(customers))
            for row, c in enumerate(customers):
                share = (c["total"] / total * 100) if total else 0
                self.cust_table.setItem(row, 0, _cell(str(row + 1), Qt.AlignCenter,
                                                       SUCCESS if row < 3 else None, row < 3))
                self.cust_table.setItem(row, 1, _cell(c["customer"]))
                self.cust_table.setItem(row, 2, _cell(f"₹{c['total']:,.2f}",
                                                       Qt.AlignRight | Qt.AlignVCenter, SUCCESS))
                self.cust_table.setItem(row, 3, _cell(f"{share:.1f}%", Qt.AlignCenter))
                self.cust_table.setRowHeight(row, 34)
            self.cust_table.setSortingEnabled(True)
        except Exception as e:
            print(f"Customers load error: {e}")

    def load_expenses(self):
        try:
            cats = self.service.get_expense_by_category()
            total = sum(c["amount"] for c in cats)
            self.exp_table.setSortingEnabled(False)
            self.exp_table.setRowCount(len(cats))
            for row, c in enumerate(cats):
                share = (c["amount"] / total * 100) if total else 0
                self.exp_table.setItem(row, 0, _cell(c["category"]))
                self.exp_table.setItem(row, 1, _cell(f"₹{c['amount']:,.2f}",
                                                      Qt.AlignRight | Qt.AlignVCenter, WARNING))
                self.exp_table.setItem(row, 2, _cell(f"{share:.1f}%", Qt.AlignCenter))
                self.exp_table.setRowHeight(row, 34)
            self.exp_table.setSortingEnabled(True)
        except Exception as e:
            print(f"Expenses load error: {e}")

    def load_low_stock(self):
        try:
            products = self.service.get_low_stock_summary()
            self.stock_table.setSortingEnabled(False)
            self.stock_table.setRowCount(len(products))
            for row, p in enumerate(products):
                self.stock_table.setItem(row, 0, _cell(p.product_name or "—"))
                self.stock_table.setItem(row, 1, _cell(p.category or "—"))
                self.stock_table.setItem(row, 2, _cell(p.brand or "—"))

                qty   = int(p.stock_quantity or 0)
                alert = int(p.min_stock_alert or 10)
                qty_item = _cell(str(qty), Qt.AlignCenter,
                                 DANGER if qty == 0 else WARNING)
                self.stock_table.setItem(row, 3, qty_item)
                self.stock_table.setItem(row, 4, _cell(str(alert), Qt.AlignCenter))

                status = "OUT OF STOCK" if qty == 0 else "LOW STOCK"
                st_item = _cell(status, Qt.AlignCenter,
                                DANGER if qty == 0 else WARNING)
                self.stock_table.setItem(row, 5, st_item)
                self.stock_table.setRowHeight(row, 34)
            self.stock_table.setSortingEnabled(True)
        except Exception as e:
            print(f"Low stock load error: {e}")