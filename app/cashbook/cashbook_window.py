from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame
)

from PySide6.QtCore import Qt

from app.cashbook.cashbook_service import CashBookService


class CashBookWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = CashBookService()

        self.setWindowTitle("📒 Cash Book")
        self.resize(1200, 700)

        self.setStyleSheet(
            """
            QWidget {
                background-color: #f4f6f9;
                font-family: 'Segoe UI';
            }
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #dfe3e8;
                border-radius: 8px;
                gridline-color: #eef0f3;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 6px;
                border: none;
                font-weight: bold;
            }
            """
        )

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # ---------- Header ----------
        header_layout = QHBoxLayout()

        title = QLabel("📒 Cash Book")
        title.setStyleSheet(
            "font-size:24px; font-weight:bold; color:#2c3e50;"
        )

        header_layout.addWidget(title)
        header_layout.addStretch()

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setStyleSheet(self._button_style("#7f8c8d", "#6c7a7d"))
        self.refresh_btn.clicked.connect(self.load_entries)

        self.add_btn = QPushButton("➕ Add Entry")
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.setStyleSheet(self._button_style("#27ae60", "#1e8449"))

        header_layout.addWidget(self.refresh_btn)
        header_layout.addWidget(self.add_btn)

        main_layout.addLayout(header_layout)

        # ---------- Summary Cards ----------
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(15)

        self.total_cash_in = self._summary_card(
            "💰 Cash In", "₹0", "#27ae60"
        )
        self.total_cash_out = self._summary_card(
            "💸 Cash Out", "₹0", "#e74c3c"
        )
        self.balance = self._summary_card(
            "📊 Balance", "₹0", "#2980b9"
        )

        summary_layout.addWidget(self.total_cash_in["frame"])
        summary_layout.addWidget(self.total_cash_out["frame"])
        summary_layout.addWidget(self.balance["frame"])

        main_layout.addLayout(summary_layout)

        # ---------- Table ----------
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Date", "Type", "Category", "Cash In", "Cash Out", "Remarks"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(
            self.table.styleSheet() +
            "alternate-background-color:#f8f9fa;"
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)

        main_layout.addWidget(self.table)

        # ---------- Footer Buttons ----------
        footer_layout = QHBoxLayout()
        footer_layout.addStretch()

        self.edit_btn = QPushButton("✏️ Edit")
        self.edit_btn.setCursor(Qt.PointingHandCursor)
        self.edit_btn.setStyleSheet(self._button_style("#2980b9", "#1f618d"))

        self.delete_btn = QPushButton("🗑️ Delete")
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setStyleSheet(self._button_style("#e74c3c", "#c0392b"))

        footer_layout.addWidget(self.edit_btn)
        footer_layout.addWidget(self.delete_btn)

        main_layout.addLayout(footer_layout)

        self.setLayout(main_layout)

        self.load_entries()

    # ---------- Helpers ----------

    def _button_style(self, bg, hover):
        return f"""
            QPushButton {{
                background-color: {bg};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
        """

    def _summary_card(self, label_text, value_text, color):
        frame = QFrame()
        frame.setStyleSheet(
            f"""
            QFrame {{
                background-color: white;
                border-left: 5px solid {color};
                border-radius: 8px;
                padding: 10px;
            }}
            """
        )

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 10, 15, 10)

        label = QLabel(label_text)
        label.setStyleSheet("color:#7f8c8d; font-size:13px; font-weight:bold;")

        value = QLabel(value_text)
        value.setStyleSheet(f"color:{color}; font-size:20px; font-weight:bold;")

        layout.addWidget(label)
        layout.addWidget(value)
        frame.setLayout(layout)

        return {"frame": frame, "label": label, "value": value}

    # ---------- Data ----------

    def load_entries(self):

        entries = self.service.get_all_entries()

        self.table.setRowCount(len(entries))

        total_in = 0
        total_out = 0

        for row, entry in enumerate(entries):

            total_in += float(entry.cash_in)
            total_out += float(entry.cash_out)

            self.table.setItem(row, 0, QTableWidgetItem(str(entry.entry_date)))
            self.table.setItem(row, 1, QTableWidgetItem(entry.transaction_type))
            self.table.setItem(row, 2, QTableWidgetItem(entry.category))
            self.table.setItem(row, 3, QTableWidgetItem(str(entry.cash_in)))
            self.table.setItem(row, 4, QTableWidgetItem(str(entry.cash_out)))
            self.table.setItem(row, 5, QTableWidgetItem(str(entry.remarks)))

        self.total_cash_in["value"].setText(f"₹{total_in:,.2f}")
        self.total_cash_out["value"].setText(f"₹{total_out:,.2f}")
        self.balance["value"].setText(f"₹{(total_in - total_out):,.2f}")