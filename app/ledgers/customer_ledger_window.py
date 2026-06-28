# customer_ledger_window.py

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDateEdit,
    QLineEdit,
    QFileDialog,
    QFrame
)
from PySide6.QtCore import QDate
from PySide6.QtGui import QColor

from app.customers.customer_service import (
    CustomerService
)

from app.ledgers.customer_ledger_service import (
    CustomerLedgerService
)


class CustomerLedgerWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.customer_service = CustomerService()
        self.service = CustomerLedgerService()

        self.setWindowTitle(
            "📗 Customer Ledger"
        )

        self.resize(
            1100,
            750
        )

        layout = QVBoxLayout()

        filter_row = QHBoxLayout()

        self.customer_combo = QComboBox()

        customers = (
            self.customer_service.get_all_customers()
        )

        for customer in customers:

            self.customer_combo.addItem(
                customer.name
            )

        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(
            QDate.currentDate().addMonths(-1)
        )

        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(
            QDate.currentDate()
        )

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(
            "🔎 Search reference..."
        )

        self.load_btn = QPushButton(
            "🔍 Load Ledger"
        )

        self.export_btn = QPushButton(
            "📤 Export CSV"
        )

        self.print_btn = QPushButton(
            "🖨️ Print"
        )

        filter_row.addWidget(QLabel("Customer:"))
        filter_row.addWidget(self.customer_combo)
        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.from_date)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.to_date)
        filter_row.addWidget(self.search_box)
        filter_row.addWidget(self.load_btn)
        filter_row.addWidget(self.export_btn)
        filter_row.addWidget(self.print_btn)

        summary_row = QHBoxLayout()

        self.total_sales = self._make_card(
            "Total Sales", "₹0.00", "#1976D2"
        )
        self.total_paid = self._make_card(
            "Total Paid", "₹0.00", "#388E3C"
        )
        self.balance = self._make_card(
            "Balance", "₹0.00", "#D32F2F"
        )

        summary_row.addWidget(self.total_sales)
        summary_row.addWidget(self.total_paid)
        summary_row.addWidget(self.balance)

        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "Date",
            "Type",
            "Reference",
            "Amount",
            "Running Balance"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)

        layout.addLayout(filter_row)
        layout.addLayout(summary_row)
        layout.addWidget(self.table)

        self.setLayout(layout)

        self.load_btn.clicked.connect(
            self.load_ledger
        )

        self.export_btn.clicked.connect(
            self.export_csv
        )

        self.print_btn.clicked.connect(
            self.print_ledger
        )

        self.search_box.textChanged.connect(
            self.filter_table
        )

    def _make_card(self, title, value, color):

        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {color}; "
            f"border-radius: 8px; padding: 10px; }}"
        )

        v = QVBoxLayout()

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            "color: white; font-size: 12px;"
        )

        value_lbl = QLabel(value)
        value_lbl.setObjectName("value_label")
        value_lbl.setStyleSheet(
            "color: white; font-size: 18px; font-weight: bold;"
        )

        v.addWidget(title_lbl)
        v.addWidget(value_lbl)

        card.setLayout(v)
        card.value_label = value_lbl

        return card

    def load_ledger(self):

        customer = (
            self.customer_combo.currentText()
        )

        from_date = self.from_date.date().toPython()
        to_date = self.to_date.date().toPython()

        data = (
            self.service.get_customer_ledger(
                customer,
                from_date,
                to_date
            )
        )

        self.total_sales.value_label.setText(
            f"₹{data['total_sales']:,.2f}"
        )

        self.total_paid.value_label.setText(
            f"₹{data['total_paid']:,.2f}"
        )

        self.balance.value_label.setText(
            f"₹{data['balance']:,.2f}"
        )

        entries = sorted(
            data["sales_entries"] + data["payment_entries"],
            key=lambda x: x["date"]
        )

        self.table.setSortingEnabled(False)

        self.table.setRowCount(
            len(entries)
        )

        running_balance = 0.0

        for row, entry in enumerate(entries):

            if entry["type"] == "Sale":
                running_balance += entry["amount"]
            else:
                running_balance -= entry["amount"]

            self.table.setItem(
                row, 0, QTableWidgetItem(str(entry["date"]))
            )

            type_item = QTableWidgetItem(entry["type"])

            if entry["type"] == "Sale":
                type_item.setForeground(QColor("#D32F2F"))
            else:
                type_item.setForeground(QColor("#388E3C"))

            self.table.setItem(row, 1, type_item)

            self.table.setItem(
                row, 2, QTableWidgetItem(entry["reference"])
            )

            self.table.setItem(
                row, 3, QTableWidgetItem(f"₹{entry['amount']:,.2f}")
            )

            self.table.setItem(
                row, 4, QTableWidgetItem(f"₹{running_balance:,.2f}")
            )

        self.table.setSortingEnabled(True)

    def filter_table(self, text):

        text = text.lower()

        for row in range(self.table.rowCount()):

            ref_item = self.table.item(row, 2)

            match = (
                text in ref_item.text().lower()
                if ref_item else False
            )

            self.table.setRowHidden(row, not match and text != "")

    def export_csv(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Ledger",
            "",
            "CSV Files (*.csv)"
        )

        if not path:
            return

        with open(path, "w", encoding="utf-8") as f:

            headers = [
                self.table.horizontalHeaderItem(i).text()
                for i in range(self.table.columnCount())
            ]

            f.write(",".join(headers) + "\n")

            for row in range(self.table.rowCount()):

                if self.table.isRowHidden(row):
                    continue

                values = [
                    self.table.item(row, col).text()
                    if self.table.item(row, col) else ""
                    for col in range(self.table.columnCount())
                ]

                f.write(",".join(values) + "\n")

    def print_ledger(self):

        import os
        import webbrowser
        from datetime import datetime

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )

        BG_DARK    = colors.HexColor("#0F172A")
        BG_CARD    = colors.HexColor("#1E293B")
        ACCENT     = colors.HexColor("#1976D2")
        TEXT_WHITE = colors.HexColor("#F1F5F9")
        TEXT_LIGHT = colors.HexColor("#94A3B8")
        BORDER     = colors.HexColor("#334155")
        RED        = colors.HexColor("#D32F2F")
        GREEN      = colors.HexColor("#388E3C")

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
        col_hdr_style = ParagraphStyle(
            "col_hdr", fontSize=7, textColor=colors.white,
            fontName="Helvetica-Bold"
        )
        cell_sale_style = ParagraphStyle(
            "cell_sale", fontSize=8, textColor=RED,
            fontName="Helvetica-Bold"
        )
        cell_payment_style = ParagraphStyle(
            "cell_payment", fontSize=8, textColor=GREEN,
            fontName="Helvetica-Bold"
        )
        summary_label_style = ParagraphStyle(
            "summary_label", fontSize=9, textColor=TEXT_LIGHT,
            fontName="Helvetica"
        )
        summary_value_style = ParagraphStyle(
            "summary_value", fontSize=11, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        balance_label_style = ParagraphStyle(
            "balance_label", fontSize=10, textColor=ACCENT,
            fontName="Helvetica-Bold"
        )
        balance_value_style = ParagraphStyle(
            "balance_value", fontSize=14, textColor=TEXT_WHITE,
            fontName="Helvetica-Bold", alignment=TA_RIGHT
        )
        footer_style = ParagraphStyle(
            "footer", fontSize=7, textColor=TEXT_LIGHT,
            fontName="Helvetica", alignment=TA_CENTER
        )

        customer = self.customer_combo.currentText()

        filename = (
            f"Customer_Ledger_{customer}.pdf"
            .replace(" ", "_")
        )

        W, H = A4
        M = 14 * mm
        CW = W - 2 * M

        def bg(canvas, doc):
            canvas.saveState()
            canvas.setFillColor(BG_DARK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.restoreState()

        pdf = SimpleDocTemplate(
            filename, pagesize=A4,
            leftMargin=M, rightMargin=M,
            topMargin=M, bottomMargin=M,
        )

        elements = []

        header_cell = [
            Paragraph("PAWAR HARDWARE", co_name),
            Spacer(1, 2 * mm),
            Paragraph("CUSTOMER LEDGER", title_style),
        ]

        header_tbl = Table([[header_cell]], colWidths=[CW])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ]))

        elements.append(header_tbl)
        elements.append(Spacer(1, 4 * mm))

        period_str = (
            f"{self.from_date.date().toString('dd-MM-yyyy')} to "
            f"{self.to_date.date().toString('dd-MM-yyyy')}"
        )

        info_rows = [
            [Paragraph("Customer", label_style),
             Paragraph(str(customer), value_style)],
            [Paragraph("Period", label_style),
             Paragraph(period_str, value_style)],
        ]

        info_tbl = Table(info_rows, colWidths=[CW * 0.3, CW * 0.7])
        info_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), BG_CARD),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))

        elements.append(info_tbl)
        elements.append(Spacer(1, 4 * mm))

        col_count = self.table.columnCount()

        hdr = [
            Paragraph(self.table.horizontalHeaderItem(i).text(), col_hdr_style)
            for i in range(col_count)
        ]

        data = [hdr]

        for row in range(self.table.rowCount()):

            if self.table.isRowHidden(row):
                continue

            ledger_type = (
                self.table.item(row, 1).text()
                if self.table.item(row, 1) else ""
            )

            cell_style = (
                cell_sale_style
                if ledger_type == "Sale"
                else cell_payment_style
            )

            row_data = []
            for col in range(col_count):
                value = (
                    self.table.item(row, col).text()
                    if self.table.item(row, col) else ""
                )
                row_data.append(Paragraph(value, cell_style))

            data.append(row_data)

        col_w = CW / col_count

        ledger_tbl = Table(data, colWidths=[col_w] * col_count, repeatRows=1)
        ledger_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), BG_CARD),
            ("LINEBELOW",     (0, 0), (-1, 0), 0.5, ACCENT),
            ("TOPPADDING",    (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND",    (0, 1), (-1, -1), BG_DARK),
            ("TOPPADDING",    (0, 1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
            ("LINEBELOW",     (0, 1), (-1, -1), 0.3, BORDER),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ]))

        elements.append(ledger_tbl)
        elements.append(Spacer(1, 6 * mm))

        summary_rows = [
            [Paragraph("Total Sales", summary_label_style),
             Paragraph(self.total_sales.value_label.text(), summary_value_style)],
            [Paragraph("Total Paid", summary_label_style),
             Paragraph(self.total_paid.value_label.text(), summary_value_style)],
            [Paragraph("BALANCE", balance_label_style),
             Paragraph(self.balance.value_label.text(), balance_value_style)],
        ]

        summary_tbl = Table(summary_rows, colWidths=[CW * 0.6, CW * 0.4])
        summary_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 1), BG_CARD),
            ("BACKGROUND",    (0, 2), (-1, 2), BG_CARD),
            ("LINEABOVE",     (0, 2), (-1, 2), 0.5, ACCENT),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (-1, -1), 12),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ]))

        elements.append(summary_tbl)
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