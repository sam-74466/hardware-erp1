from __future__ import annotations

import os
import webbrowser
import csv
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QComboBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QSplitter,
    QAbstractItemView, QFileDialog
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor


from app.expenses.expense_service import ExpenseService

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

CATEGORY_COLORS = {
    "Rent":        QColor("#1e3a5f"),
    "Electricity": QColor("#1a3d2b"),
    "Salary":      QColor("#3d2a0a"),
    "Petrol":      QColor("#2d1a3d"),
    "Transport":   QColor("#1a2d3d"),
    "Office":      QColor("#1e293b"),
    "Other":       QColor("#2d2d2d"),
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
    padding-top: 8px;
}}
QLabel#field_label {{
    font-size: 12px;
    color: {TEXT_SUB};
    padding-top: 4px;
}}
QLabel#summary_val {{
    font-size: 15px;
    font-weight: bold;
    color: {WARNING};
}}
QLabel#summary_lbl {{
    font-size: 10px;
    color: {TEXT_SUB};
    letter-spacing: 1px;
}}
QLineEdit, QComboBox {{
    background-color: {SURFACE};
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
QPushButton#btn_print:hover {{ background-color: #2563eb; color: white; }}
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


# ── MAIN WINDOW ───────────────────────────────────────────────────────────────

class ExpenseWindow(QWidget):

    COLUMNS = [
        ("Expense No",  110),
        ("Date",         90),
        ("Category",    100),
        ("Expense",     160),
        ("Amount",       90),
        ("Mode",         80),
        ("Remarks",     200),
    ]

    CATEGORIES = ["Rent", "Electricity", "Salary", "Petrol", "Transport", "Office", "Other"]
    MODES      = ["Cash", "UPI", "Bank"]

    def __init__(self):
        super().__init__()
        self.service = ExpenseService()
        self.selected_expense_id: int | None = None

        self.setWindowTitle("Expense Management — Pawar Hardware ERP")
        self.resize(1280, 720)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ── Header ──
        header = QHBoxLayout()
        title = QLabel("💸  Expense Management")
        title.setObjectName("page_title")

        self.record_count = QLabel("")
        self.record_count.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")

        self.btn_export = QPushButton("⬇  Export CSV")
        self.btn_export.setObjectName("btn_export")
        self.btn_export.setFixedHeight(34)
        self.btn_export.clicked.connect(self.export_csv)

        self.btn_print = QPushButton("🖨  Print Receipt")
        self.btn_print.setObjectName("btn_print")
        self.btn_print.setFixedHeight(34)
        self.btn_print.setEnabled(False)
        self.btn_print.clicked.connect(self.print_receipt)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.record_count)
        header.addWidget(self.btn_export)
        header.addWidget(self.btn_print)
        root.addLayout(header)

        # ── Summary Bar ──
        root.addWidget(self._build_summary_bar())

        # ── Splitter ──
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form())
        splitter.addWidget(self._build_table())
        splitter.setSizes([300, 980])
        root.addWidget(splitter)

        self.load_expenses()

    # ── SUMMARY BAR ───────────────────────────────────────────────────────────

    def _build_summary_bar(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet(f"background-color: {SURFACE_MID}; border-radius: 8px;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(40)

        self._summary_widgets = {}
        for key in ["Total", "Cash", "UPI", "Bank"]:
            col = QVBoxLayout()
            val = QLabel("₹0")
            val.setObjectName("summary_val")
            lbl = QLabel(key.upper())
            lbl.setObjectName("summary_lbl")
            col.addWidget(val, alignment=Qt.AlignCenter)
            col.addWidget(lbl, alignment=Qt.AlignCenter)
            layout.addLayout(col)
            self._summary_widgets[key] = val

        layout.addStretch()
        return bar

    def _refresh_summary(self, expenses):
        totals = {"Total": 0.0, "Cash": 0.0, "UPI": 0.0, "Bank": 0.0}
        for e in expenses:
            amt = float(e.amount or 0)
            totals["Total"] += amt
            if e.payment_mode in totals:
                totals[e.payment_mode] += amt
        for key, widget in self._summary_widgets.items():
            widget.setText(f"₹{totals[key]:,.0f}")

    # ── FORM ──────────────────────────────────────────────────────────────────

    def _build_form(self) -> QWidget:
        outer = QWidget()
        layout = QVBoxLayout(outer)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(4)

        self.expense_no_lbl = QLabel(f"#{self.service.generate_expense_no()}")
        self.expense_no_lbl.setStyleSheet(f"color: {TEXT_SUB}; font-size: 11px;")
        layout.addWidget(self.expense_no_lbl)

        layout.addWidget(_lbl("EXPENSE DETAILS", "section_label"))
        layout.addWidget(_divider())

        layout.addWidget(_lbl("Category"))
        self.f_category = QComboBox()
        self.f_category.addItems(self.CATEGORIES)
        layout.addWidget(self.f_category)

        layout.addWidget(_lbl("Expense Name *"))
        self.f_name = QLineEdit()
        self.f_name.setPlaceholderText("e.g. Monthly Rent")
        layout.addWidget(self.f_name)

        layout.addWidget(_lbl("Amount (₹) *"))
        self.f_amount = QLineEdit()
        self.f_amount.setPlaceholderText("0.00")
        layout.addWidget(self.f_amount)

        layout.addWidget(_lbl("Payment Mode"))
        self.f_mode = QComboBox()
        self.f_mode.addItems(self.MODES)
        layout.addWidget(self.f_mode)

        layout.addWidget(_lbl("Remarks"))
        self.f_remarks = QLineEdit()
        self.f_remarks.setPlaceholderText("Optional notes")
        layout.addWidget(self.f_remarks)

        layout.addStretch()

        # ── Buttons ──
        self.btn_save = QPushButton("💾  Save Expense")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self.save_expense)

        self.btn_update = QPushButton("✏️  Update Expense")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self.update_expense)

        row = QHBoxLayout()
        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_expense)

        self.btn_clear = QPushButton("↩  Clear")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        row.addWidget(self.btn_delete)
        row.addWidget(self.btn_clear)

        layout.addWidget(self.btn_save)
        layout.addWidget(self.btn_update)
        layout.addLayout(row)

        return outer

    # ── TABLE ─────────────────────────────────────────────────────────────────

    def _build_table(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Filter row
        filter_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_bar")
        self.search_input.setPlaceholderText("🔍  Search by name, category, mode…")
        self.search_input.textChanged.connect(self._on_search)

        self.filter_category = QComboBox()
        self.filter_category.addItem("All Categories")
        self.filter_category.addItems(self.CATEGORIES)
        self.filter_category.setFixedWidth(150)
        self.filter_category.currentTextChanged.connect(self.load_expenses)

        filter_row.addWidget(self.search_input)
        filter_row.addWidget(self.filter_category)
        layout.addLayout(filter_row)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.cellClicked.connect(self.select_expense)

        hh = self.table.horizontalHeader()
        for i, (_, width) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, width)
        hh.setStretchLastSection(True)

        layout.addWidget(self.table)
        return panel

    # ── SEARCH DEBOUNCE ───────────────────────────────────────────────────────

    def _on_search(self):
        if not hasattr(self, "_search_timer"):
            self._search_timer = QTimer(self)
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_expenses)
        self._search_timer.start(250)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _amt_val(self) -> float:
        try:
            v = float(self.f_amount.text().strip())
            if v <= 0:
                raise ValueError
            return v
        except ValueError:
            raise ValueError("Enter a valid amount greater than zero.")

    def save_expense(self):
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Expense name is required!")
            self.f_name.setFocus()
            return
        try:
            self.service.add_expense(
                category     = self.f_category.currentText(),
                expense_name = self.f_name.text(),
                amount       = self._amt_val(),
                payment_mode = self.f_mode.currentText(),
                remarks      = self.f_remarks.text(),
            )
            QMessageBox.information(self, "Saved", "✅ Expense saved successfully!")
            self.clear_form()
            self.load_expenses()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_expense(self):
        if not self.selected_expense_id:
            return
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Validation", "Expense name is required!")
            return
        try:
            self.service.update_expense(
                expense_id   = self.selected_expense_id,
                category     = self.f_category.currentText(),
                expense_name = self.f_name.text(),
                amount       = self._amt_val(),
                payment_mode = self.f_mode.currentText(),
                remarks      = self.f_remarks.text(),
            )
            QMessageBox.information(self, "Updated", "✅ Expense updated successfully!")
            self.clear_form()
            self.load_expenses()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_expense(self):
        if not self.selected_expense_id:
            return
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this expense permanently?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_expense(self.selected_expense_id)
                QMessageBox.information(self, "Deleted", "✅ Expense deleted.")
                self.clear_form()
                self.load_expenses()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # ── LOAD TABLE ────────────────────────────────────────────────────────────

    def load_expenses(self):
        try:
            keyword  = self.search_input.text().strip()
            cat      = self.filter_category.currentText()

            if keyword:
                expenses = self.service.search_expenses(keyword)
            elif cat != "All Categories":
                expenses = self.service.get_expenses_by_category(cat)
            else:
                expenses = self.service.get_all_expenses()

            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(expenses))

            for row, e in enumerate(expenses):
                date_str = e.expense_date.strftime("%d-%m-%Y") if e.expense_date else ""
                values = [
                    e.expense_no or "",
                    date_str,
                    e.category or "",
                    e.expense_name or "",
                    f"₹{float(e.amount or 0):,.2f}",
                    e.payment_mode or "",
                    e.remarks or "",
                ]
                row_bg = CATEGORY_COLORS.get(e.category)
                for col, val in enumerate(values):
                    item = QTableWidgetItem(val)
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                    if row_bg:
                        item.setBackground(row_bg)
                    self.table.setItem(row, col, item)
                self.table.setRowHeight(row, 34)

            self.table.setSortingEnabled(True)
            n = len(expenses)
            self.record_count.setText(f"{n} record{'s' if n != 1 else ''}")
            self._refresh_summary(expenses)

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    # ── SELECT ROW ────────────────────────────────────────────────────────────

    def select_expense(self, row: int, _col: int):
        try:
            exp_no = self.table.item(row, 0).text()
            expenses = self.service.get_all_expenses()
            match = next((e for e in expenses if e.expense_no == exp_no), None)
            if not match:
                return
            self.selected_expense_id = match.expense_id

            idx = self.f_category.findText(match.category or "")
            self.f_category.setCurrentIndex(idx if idx >= 0 else 0)
            self.f_name.setText(match.expense_name or "")
            self.f_amount.setText(str(match.amount or ""))
            idx2 = self.f_mode.findText(match.payment_mode or "")
            self.f_mode.setCurrentIndex(idx2 if idx2 >= 0 else 0)
            self.f_remarks.setText(match.remarks or "")

            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(True)
            self.btn_delete.setEnabled(True)
            self.btn_print.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── CLEAR ─────────────────────────────────────────────────────────────────

    def clear_form(self):
        self.selected_expense_id = None
        self.f_name.clear()
        self.f_amount.clear()
        self.f_remarks.clear()
        self.f_category.setCurrentIndex(0)
        self.f_mode.setCurrentIndex(0)
        self.expense_no_lbl.setText(f"#{self.service.generate_expense_no()}")
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.btn_print.setEnabled(False)
        self.f_name.setFocus()

    # ── EXPORT CSV ────────────────────────────────────────────────────────────

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Expenses", "expenses_export.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            rows = self.service.get_expenses_as_dicts()
            if not rows:
                QMessageBox.information(self, "Export", "No expenses to export.")
                return
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            QMessageBox.information(self, "Exported", f"✅ Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    # ── PRINT RECEIPT ─────────────────────────────────────────────────────────

   # expense_window.py — updated print_receipt method only (rest of file unchanged)

    def print_receipt(self):

        if not self.selected_expense_id:
            return

        expenses = self.service.get_all_expenses()

        e = next(
            (
                x for x in expenses
                if x.expense_id == self.selected_expense_id
            ),
            None
        )

        if not e:
            return

        from reportlab.lib.pagesizes import A5
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )

        BG_DARK    = colors.HexColor("#0F172A")
        BG_CARD    = colors.HexColor("#1E293B")
        ACCENT     = colors.HexColor("#F59E0B")
        TEXT_WHITE = colors.HexColor("#F1F5F9")
        TEXT_LIGHT = colors.HexColor("#94A3B8")
        BORDER     = colors.HexColor("#334155")

        co_name = ParagraphStyle(
            "co_name", fontSize=16, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_CENTER
        )
        title_style = ParagraphStyle(
            "title", fontSize=11, textColor=ACCENT,
            fontName="Helvetica-Bold", alignment=TA_CENTER, letterSpacing=2
        )
        label_style = ParagraphStyle(
            "label", fontSize=9, textColor=TEXT_LIGHT, fontName="Helvetica"
        )
        value_style = ParagraphStyle(
            "value", fontSize=10, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        amount_style = ParagraphStyle(
            "amount", fontSize=16, textColor=ACCENT,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        footer_style = ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        )

        filename = f"Expense_{e.expense_no}.pdf"

        W, H = A5
        M = 10 * mm
        CW = W - 2 * M

        def bg(canvas, doc):
            canvas.saveState()
            canvas.setFillColor(BG_DARK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.restoreState()

        pdf = SimpleDocTemplate(
            filename, pagesize=A5,
            leftMargin=M, rightMargin=M,
            topMargin=M, bottomMargin=M,
        )

        elements = []

        header_cell = [
            Paragraph("PAWAR HARDWARE", co_name),
            Spacer(1, 2 * mm),
            Paragraph("EXPENSE RECEIPT", title_style),
        ]

        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 4 * mm))

        date_str = (
            e.expense_date.strftime("%d %b %Y")
            if e.expense_date else "—"
        )

        rows = [
            [Paragraph("Expense No", label_style),
             Paragraph(str(e.expense_no or "—"), value_style)],
            [Paragraph("Date", label_style),
             Paragraph(date_str, value_style)],
            [Paragraph("Category", label_style),
             Paragraph(str(e.category or "—"), value_style)],
            [Paragraph("Expense Name", label_style),
             Paragraph(str(e.expense_name or "—"), value_style)],
            [Paragraph("Payment Mode", label_style),
             Paragraph(str(e.payment_mode or "—"), value_style)],
            [Paragraph("Remarks", label_style),
             Paragraph(str(e.remarks or "—"), value_style)],
        ]

        details_tbl = Table(rows, colWidths=[CW * 0.4, CW * 0.6])
        details_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
            ("LINEBELOW",     (0, 0), (-1, -2), 0.3, BORDER),
        ]))

        elements.append(details_tbl)
        elements.append(Spacer(1, 4 * mm))

        amount_tbl = Table(
            [[
                Paragraph("AMOUNT", title_style),
                Paragraph(f"₹{float(e.amount or 0):,.2f}", amount_style),
            ]],
            colWidths=[CW * 0.4, CW * 0.6],
        )
        amount_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("LINEABOVE",     (0, 0), (-1, 0), 0.5, ACCENT),
            ("TOPPADDING",    (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))

        elements.append(amount_tbl)
        elements.append(Spacer(1, 6 * mm))

        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=BORDER)
        )
        elements.append(Spacer(1, 2 * mm))

        elements.append(
            Paragraph(
                f"Printed on {datetime.now().strftime('%d %b %Y %H:%M')}",
                footer_style
            )
        )

        pdf.build(elements, onFirstPage=bg, onLaterPages=bg)

        filepath = os.path.abspath(filename)
        webbrowser.open(filepath)