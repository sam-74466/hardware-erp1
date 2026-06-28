# supplier_ledger_window.py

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

from app.suppliers.supplier_service import (
    SupplierService
)

from app.ledgers.supplier_ledger_service import (
    SupplierLedgerService
)


class SupplierLedgerWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.supplier_service = SupplierService()
        self.service = SupplierLedgerService()

        self.setWindowTitle(
            "📘 Supplier Ledger"
        )

        self.resize(
            1100,
            750
        )

        layout = QVBoxLayout()

        filter_row = QHBoxLayout()

        self.supplier_combo = QComboBox()

        suppliers = (
            self.supplier_service.get_all_suppliers()
        )

        for supplier in suppliers:

            self.supplier_combo.addItem(
                supplier.supplier_name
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

        filter_row.addWidget(QLabel("Supplier:"))
        filter_row.addWidget(self.supplier_combo)
        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.from_date)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.to_date)
        filter_row.addWidget(self.search_box)
        filter_row.addWidget(self.load_btn)
        filter_row.addWidget(self.export_btn)
        filter_row.addWidget(self.print_btn)

        summary_row = QHBoxLayout()

        self.total_purchase = self._make_card(
            "Total Purchase", "₹0.00", "#1976D2"
        )
        self.total_paid = self._make_card(
            "Total Paid", "₹0.00", "#388E3C"
        )
        self.balance = self._make_card(
            "Balance", "₹0.00", "#D32F2F"
        )

        summary_row.addWidget(self.total_purchase)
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
        value_lbl.setStyleSheet(
            "color: white; font-size: 18px; font-weight: bold;"
        )

        v.addWidget(title_lbl)
        v.addWidget(value_lbl)

        card.setLayout(v)
        card.value_label = value_lbl

        return card

    def load_ledger(self):

        supplier = (
            self.supplier_combo.currentText()
        )

        from_date = self.from_date.date().toPython()
        to_date = self.to_date.date().toPython()

        data = (
            self.service.get_supplier_ledger(
                supplier,
                from_date,
                to_date
            )
        )

        self.total_purchase.value_label.setText(
            f"₹{data['total_purchase']:,.2f}"
        )

        self.total_paid.value_label.setText(
            f"₹{data['total_paid']:,.2f}"
        )

        self.balance.value_label.setText(
            f"₹{data['balance']:,.2f}"
        )

        entries = sorted(
            data["purchase_entries"] + data["payment_entries"],
            key=lambda x: x["date"]
        )

        self.table.setSortingEnabled(False)

        self.table.setRowCount(
            len(entries)
        )

        running_balance = 0.0

        for row, entry in enumerate(entries):

            if entry["type"] == "Purchase":
                running_balance += entry["amount"]
            else:
                running_balance -= entry["amount"]

            self.table.setItem(
                row, 0, QTableWidgetItem(str(entry["date"]))
            )

            type_item = QTableWidgetItem(entry["type"])

            if entry["type"] == "Purchase":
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
    
        supplier = self.supplier_combo.currentText()
    
        filename = (
            f"Supplier_Ledger_{supplier}.html"
            .replace(" ", "_")
        )
    
        html = f"""
        <html>
        <head>
            <title>Supplier Ledger</title>
    
            <style>
                body {{
                    font-family: Segoe UI;
                    padding: 30px;
                }}
    
                h2 {{
                    border-bottom: 2px solid #1976D2;
                    padding-bottom: 10px;
                }}
    
                table {{
                    width: 100%;
                    border-collapse: collapse;
                }}
    
                th {{
                    background: #1976D2;
                    color: white;
                    padding: 10px;
                    border: 1px solid #ccc;
                }}
    
                td {{
                    padding: 8px;
                    border: 1px solid #ddd;
                    text-align: center;
                }}
    
                .purchase {{
                    color: #D32F2F;
                    font-weight: bold;
                }}
    
                .payment {{
                    color: #388E3C;
                    font-weight: bold;
                }}
            </style>
        </head>
    
        <body>
    
            <h2>
                Pawar Hardware — Supplier Ledger
            </h2>
    
            <p>
                <b>Supplier:</b> {supplier}
            </p>
    
            <p>
                <b>Period:</b>
                {self.from_date.date().toString("dd-MM-yyyy")}
                to
                {self.to_date.date().toString("dd-MM-yyyy")}
            </p>
    
            <table>
    
                <tr>
        """
    
        # Header
        for i in range(self.table.columnCount()):
            html += (
                f"<th>"
                f"{self.table.horizontalHeaderItem(i).text()}"
                f"</th>"
            )
    
        html += "</tr>"
    
        # Rows
        for row in range(self.table.rowCount()):
    
            if self.table.isRowHidden(row):
                continue
    
            ledger_type = (
                self.table.item(row, 1).text()
                if self.table.item(row, 1)
                else ""
            )
    
            css = (
                "purchase"
                if ledger_type == "Purchase"
                else "payment"
            )
    
            html += f"<tr class='{css}'>"
    
            for col in range(self.table.columnCount()):
    
                value = ""
    
                if self.table.item(row, col):
                    value = self.table.item(row, col).text()
    
                html += f"<td>{value}</td>"
    
            html += "</tr>"
    
        html += f"""
            </table>
    
            <br><br>
    
            <h3>
                Total Purchase :
                {self.total_purchase.value_label.text()}
            </h3>
    
            <h3>
                Total Paid :
                {self.total_paid.value_label.text()}
            </h3>
    
            <h2>
                Balance :
                {self.balance.value_label.text()}
            </h2>
    
            <br>
    
            <small>
                Printed on
                {datetime.now().strftime('%d %b %Y %H:%M')}
            </small>
    
        </body>
        </html>
        """
    
        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as f:
            f.write(html)
    
        filepath = os.path.abspath(
            filename
        )
    
        webbrowser.open(
            filepath
        )