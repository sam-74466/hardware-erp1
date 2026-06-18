from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem
)

from app.customers.customer_service import CustomerService


class CustomerWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = CustomerService()

        self.selected_customer_id = None

        self.setWindowTitle(
            "Customer Management"
        )

        layout = QVBoxLayout()

        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Search Customer"
        )

        self.search_input.textChanged.connect(
            self.load_customers
        )

        self.name_input = QLineEdit()

        self.name_input.setPlaceholderText(
            "Customer Name"
        )

        self.mobile_input = QLineEdit()

        self.mobile_input.setPlaceholderText(
            "Mobile Number"
        )

        self.gst_input = QLineEdit()

        self.gst_input.setPlaceholderText(
            "GST Number"
        )

        self.address_input = QLineEdit()

        self.address_input.setPlaceholderText(
            "Address"
        )

        self.save_btn = QPushButton(
            "Save Customer"
        )

        self.save_btn.clicked.connect(
            self.save_customer
        )

        self.update_btn = QPushButton(
            "Update Customer"
        )

        self.update_btn.clicked.connect(
            self.update_customer
        )

        self.delete_btn = QPushButton(
            "Delete Customer"
        )

        self.delete_btn.clicked.connect(
            self.delete_customer
        )

        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "Name",
                "Mobile",
                "GST",
                "Address"
            ]
        )

        self.table.cellClicked.connect(
            self.select_customer
        )

        btn_layout = QHBoxLayout()

        btn_layout.addWidget(
            self.save_btn
        )

        btn_layout.addWidget(
            self.update_btn
        )

        btn_layout.addWidget(
            self.delete_btn
        )

        layout.addWidget(
            QLabel("Customer Management")
        )

        layout.addWidget(
            self.search_input
        )

        layout.addWidget(
            self.name_input
        )

        layout.addWidget(
            self.mobile_input
        )

        layout.addWidget(
            self.gst_input
        )

        layout.addWidget(
            self.address_input
        )

        layout.addLayout(
            btn_layout
        )

        layout.addWidget(
            self.table
        )

        self.setLayout(layout)

        self.load_customers()

    def save_customer(self):

        try:

            self.service.add_customer(
                self.name_input.text(),
                self.mobile_input.text(),
                self.gst_input.text(),
                self.address_input.text()
            )

            self.clear_form()

            self.load_customers()

            QMessageBox.information(
                self,
                "Success",
                "Customer Saved"
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    def load_customers(self):

        customers = self.service.get_all_customers()

        search = self.search_input.text().lower()

        filtered = []

        for c in customers:

            if search in c.name.lower():

                filtered.append(c)

        self.table.setRowCount(
            len(filtered)
        )

        for row, customer in enumerate(filtered):

            self.table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(customer.customer_id)
                )
            )

            self.table.setItem(
                row,
                1,
                QTableWidgetItem(
                    customer.name or ""
                )
            )

            self.table.setItem(
                row,
                2,
                QTableWidgetItem(
                    customer.mobile or ""
                )
            )

            self.table.setItem(
                row,
                3,
                QTableWidgetItem(
                    customer.gst_number or ""
                )
            )

            self.table.setItem(
                row,
                4,
                QTableWidgetItem(
                    customer.address or ""
                )
            )

    def select_customer(
        self,
        row,
        column
    ):

        self.selected_customer_id = int(
            self.table.item(
                row,
                0
            ).text()
        )

        self.name_input.setText(
            self.table.item(
                row,
                1
            ).text()
        )

        self.mobile_input.setText(
            self.table.item(
                row,
                2
            ).text()
        )

        self.gst_input.setText(
            self.table.item(
                row,
                3
            ).text()
        )

        self.address_input.setText(
            self.table.item(
                row,
                4
            ).text()
        )

    def update_customer(self):

        if not self.selected_customer_id:
            return

        self.service.update_customer(
            self.selected_customer_id,
            self.name_input.text(),
            self.mobile_input.text(),
            self.gst_input.text(),
            self.address_input.text()
        )

        self.load_customers()

        self.clear_form()

    def delete_customer(self):

        if not self.selected_customer_id:
            return

        self.service.delete_customer(
            self.selected_customer_id
        )

        self.load_customers()

        self.clear_form()

    def clear_form(self):

        self.selected_customer_id = None

        self.name_input.clear()

        self.mobile_input.clear()

        self.gst_input.clear()

        self.address_input.clear()