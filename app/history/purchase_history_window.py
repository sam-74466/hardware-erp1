from __future__ import annotations

import csv
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QAbstractItemView, QFileDialog, QDialog, QComboBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

from app.purchases.purchase_service import PurchaseService

# ── THEME ─────────────────────────────────────────────────────────────────────

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
SUCCESS       = "#22C55E"
DANGER        = "#EF4444"
WARNING       = "#F59E0B"

STATUS_COLORS = {
    "Paid":           QColor("#1a3d2b"),
    "Partial":        QColor("#3d2a0a"),
    "Unpaid":         QColor("#3d1a1a"),
    "pending":        QColor("#3d2a0a"),
    "paid":           QColor("#1a3d2b"),
    "partial":        QColor("#3d2a0a"),
}

STATUS_TEXT = {
    "Paid":    SUCCESS,
    "Partial": WARNING,
    "Unpaid":  DANGER,
    "paid":    SUCCESS,
    "partial": WARNING,
    "pending": WARNING,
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
QLabel#section_label {{
    font-size: 10px;
    font-weight: bold;
    color: {TEXT_SUB};
    letter-spacing: 2px;
}}
QLabel#summary_val {{
    font-size: 15px;
    font-weight: bold;
    color: {WARNING};
}}
QLabel#summary_val_green {{
    font-size: 15px;
    font-weight: bold;
    color: {SUCCESS};
}}
QLabel#summary_val_red {{
    font-size: 15px;
    font-weight: bold;
    color: {DANGER};
}}
QLabel#summary_lbl {{
    font-size: 10px;
    color: {TEXT_SUB};
    letter-spacing: 1px;
}}
QLineEdit, QComboBox {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
}}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid {PRIMARY}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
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
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_refresh:hover {{ background-color: {SURFACE_LIGHT}; }}
QPushButton#btn_export {{
    background-color: #14532d;
    color: #86efac;
    border: 1px solid {SUCCESS};
}}
QPushButton#btn_export:hover {{ background-color: {SUCCESS}; color: white; }}
QPushButton#btn_print {{
    background-color: #1e3a5f;
    color: #93c5fd;
    border: 1px solid #3b82f6;
}}
QPushButton#btn_print:hover {{ background-color: {PRIMARY}; color: white; }}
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
QScrollBar:vertical {{
    background: {SURFACE}; width: 6px; border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _lbl(text: str, kind: str = "section_label") -> QLabel:
    l = QLabel(text)
    l.setObjectName(kind)
    return l


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return f


# ── MAIN WINDOW ───────────────────────────────────────────────────────────────

class PurchaseHistoryWindow(QWidget):

    COLUMNS = [
        ("Purchase No",  120),
        ("Date",          90),
        ("Supplier",     150),
        ("Product",      160),
        ("Qty",           60),
        ("GST (₹)",       90),
        ("Amount (₹)",   110),
        ("Paid (₹)",     100),
        ("Balance (₹)",  100),
        ("Status",        90),
    ]

    def __init__(self):
        super().__init__()
        self.service = PurchaseService()
        self.selected_row_data: dict | None = None

        self.setWindowTitle("Purchase History — Pawar Hardware ERP")
        self.resize(1380, 720)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ── Header ──
        header = QHBoxLayout()
        title = QLabel("🛒  Purchase History")
        title.setObjectName("page_title")

        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")

        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setObjectName("btn_refresh")
        self.btn_refresh.setFixedHeight(34)
        self.btn_refresh.clicked.connect(self.load_purchases)

        self.btn_export = QPushButton("⬇  Export CSV")
        self.btn_export.setObjectName("btn_export")
        self.btn_export.setFixedHeight(34)
        self.btn_export.clicked.connect(self.export_csv)

        self.btn_print = QPushButton("🖨  Print")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setFixedHeight(34)
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_purchase)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        header.addWidget(self.btn_refresh)
        header.addWidget(self.btn_export)
        header.addWidget(self.btn_print)
        root.addLayout(header)

        # ── Summary Bar ──
        root.addWidget(self._build_summary_bar())

        # ── Filter Row ──
        root.addWidget(self._build_filter_row())

        # ── Table ──
        root.addWidget(self._build_table())

        self.load_purchases()

    # ── SUMMARY BAR ───────────────────────────────────────────────────────────

    def _build_summary_bar(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet(f"background-color: {SURFACE_MID}; border-radius: 8px;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(0)

        summaries = [
            ("total_amt",  "TOTAL PURCHASE", "summary_val"),
            ("total_gst",  "TOTAL GST",      "summary_val"),
            ("total_paid", "TOTAL PAID",     "summary_val_green"),
            ("total_due",  "OUTSTANDING",    "summary_val_red"),
            ("total_count","RECORDS",        "summary_val"),
        ]

        self._summary = {}
        for i, (key, label, style) in enumerate(summaries):
            if i > 0:
                sep = QFrame()
                sep.setFrameShape(QFrame.VLine)
                sep.setStyleSheet(f"color: {SURFACE_LIGHT};")
                layout.addWidget(sep)

            col = QVBoxLayout()
            val = QLabel("—")
            val.setObjectName(style)
            lbl = QLabel(label)
            lbl.setObjectName("summary_lbl")
            col.addWidget(val, alignment=Qt.AlignCenter)
            col.addWidget(lbl, alignment=Qt.AlignCenter)
            layout.addLayout(col)
            self._summary[key] = val

        return bar

    def _refresh_summary(self, purchases):
        total_amt  = sum(float(p.total_amount  or 0) for p in purchases)
        total_gst  = sum(float(p.gst_amount    or 0) for p in purchases)
        total_due  = sum(float(p.balance_due   or 0) for p in purchases)
        total_paid = total_amt - total_due

        self._summary["total_amt"].setText(f"₹{total_amt:,.0f}")
        self._summary["total_gst"].setText(f"₹{total_gst:,.0f}")
        self._summary["total_paid"].setText(f"₹{total_paid:,.0f}")
        self._summary["total_due"].setText(f"₹{total_due:,.0f}")
        self._summary["total_count"].setText(str(len(purchases)))

    # ── FILTER ROW ────────────────────────────────────────────────────────────

    def _build_filter_row(self) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText(
            "🔍  Search by purchase no, supplier, product…"
        )
        self.search_input.textChanged.connect(self._on_search)

        self.filter_status = QComboBox()
        self.filter_status.addItems(["All Status", "Paid", "Partial", "Unpaid"])
        self.filter_status.setFixedWidth(130)
        self.filter_status.currentTextChanged.connect(self.load_purchases)

        layout.addWidget(self.search_input)
        layout.addWidget(self.filter_status)
        return row

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table(self) -> QWidget:
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self._on_row_clicked)

        hh = self.table.horizontalHeader()
        for i, (_, width) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, width)
        hh.setStretchLastSection(True)

        return self.table

    # ── SEARCH DEBOUNCE ───────────────────────────────────────────────────────

    def _on_search(self):
        if not hasattr(self, "_search_timer"):
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_purchases)
        self._search_timer.start(250)

    # ── LOAD / FILL ───────────────────────────────────────────────────────────

    def load_purchases(self):
        try:
            keyword = self.search_input.text().strip()
            status  = self.filter_status.currentText()

            purchases = (
                self.service.search_purchases(keyword)
                if keyword else
                self.service.get_all_purchases()
            )

            # client-side status filter
            if status != "All Status":
                purchases = [
                    p for p in purchases
                    if (p.payment_status.value
                        if hasattr(p.payment_status, "value")
                        else str(p.payment_status)).lower() == status.lower()
                ]

            self._fill_table(purchases)

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Load Error", str(e))

    def _fill_table(self, purchases):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(purchases))

        for row, p in enumerate(purchases):
            status_raw = (
                p.payment_status.value
                if hasattr(p.payment_status, "value")
                else str(p.payment_status)
            )
            date_str = (
                p.purchase_date.strftime("%d-%m-%Y")
                if p.purchase_date else ""
            )
            paid_amt = float(p.total_amount or 0) - float(p.balance_due or 0)

            values = [
                p.purchase_no         or "",
                date_str,
                p.supplier_name       or "",
                p.product_name        or "",
                str(p.quantity_ordered or ""),
                f"₹{float(p.gst_amount    or 0):,.2f}",
                f"₹{float(p.total_amount  or 0):,.2f}",
                f"₹{paid_amt:,.2f}",
                f"₹{float(p.balance_due   or 0):,.2f}",
                status_raw,
            ]

            row_bg   = STATUS_COLORS.get(status_raw)
            text_col = STATUS_TEXT.get(status_raw)

            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if row_bg:
                    item.setBackground(row_bg)
                # colour only the Status cell text
                if col == 9 and text_col:
                    item.setForeground(QColor(text_col))
                self.table.setItem(row, col, item)

            self.table.setRowHeight(row, 34)

        self.table.setSortingEnabled(True)
        n = len(purchases)
        self.record_count.setText(f"{n} record{'s' if n != 1 else ''}")
        self._refresh_summary(purchases)

    # ── ROW CLICK ─────────────────────────────────────────────────────────────

    def _on_row_clicked(self, row: int, _col: int):
        try:
            self.selected_row_data = {
                self.COLUMNS[c][0]: self.table.item(row, c).text()
                for c in range(len(self.COLUMNS))
                if self.table.item(row, c)
            }
            self.btn_print.setEnabled(True)
        except Exception:
            pass

    # ── EXPORT CSV ────────────────────────────────────────────────────────────

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Purchases", "purchase_history.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            purchases = self.service.get_all_purchases()
            if not purchases:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.information(self, "Export", "No records to export.")
                return

            rows = []
            for p in purchases:
                status_raw = (
                    p.payment_status.value
                    if hasattr(p.payment_status, "value")
                    else str(p.payment_status)
                )
                rows.append({
                    "Purchase No":   p.purchase_no,
                    "Date":          p.purchase_date.strftime("%d-%m-%Y") if p.purchase_date else "",
                    "Supplier":      p.supplier_name,
                    "Product":       p.product_name,
                    "Qty":           p.quantity_ordered,
                    "GST (₹)":       float(p.gst_amount   or 0),
                    "Amount (₹)":    float(p.total_amount  or 0),
                    "Balance (₹)":   float(p.balance_due   or 0),
                    "Status":        status_raw,
                })

            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Exported", f"✅ Saved to:\n{path}")
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Export Error", str(e))

    # ── PRINT ─────────────────────────────────────────────────────────────────

    def print_purchase(self):
        if not self.selected_row_data:
            return

        d = self.selected_row_data
        html = f"""
        <html><body style="font-family:Segoe UI,sans-serif; padding:20px;">
        <h2 style="border-bottom:2px solid #2563EB; padding-bottom:8px;">
            Pawar Hardware — Purchase Record
        </h2>
        <table cellspacing="8" style="font-size:14px; width:100%;">
            <tr><td><b>Purchase No</b></td><td>{d.get("Purchase No","—")}</td>
                <td><b>Date</b></td><td>{d.get("Date","—")}</td></tr>
            <tr><td><b>Supplier</b></td><td>{d.get("Supplier","—")}</td>
                <td><b>Product</b></td><td>{d.get("Product","—")}</td></tr>
            <tr><td><b>Quantity</b></td><td>{d.get("Qty","—")}</td>
                <td><b>GST</b></td><td>{d.get("GST (₹)","—")}</td></tr>
            <tr><td><b>Total Amount</b></td>
                <td style="font-size:16px; font-weight:bold; color:#f59e0b;">
                    {d.get("Amount (₹)","—")}</td>
                <td><b>Paid</b></td>
                <td style="color:#22c55e;">{d.get("Paid (₹)","—")}</td></tr>
            <tr><td><b>Balance Due</b></td>
                <td style="color:#ef4444;">{d.get("Balance (₹)","—")}</td>
                <td><b>Status</b></td><td>{d.get("Status","—")}</td></tr>
        </table>
        <p style="color:gray; font-size:11px; margin-top:20px;">
            Printed on {datetime.now().strftime("%d %b %Y %H:%M")}
        </p>
        </body></html>
        """

        printer = QPrinter()
        dialog  = QPrintDialog(printer, self)
        if dialog.exec() == QDialog.Accepted:
            from PySide6.QtGui import QTextDocument
            doc = QTextDocument()
            doc.setHtml(html)
            doc.print_(printer)