from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView
)

from app.products.product_service import ProductService


class ProductWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = ProductService()

        self.setWindowTitle("Product Management")
        self.resize(900, 600)

        layout = QVBoxLayout()

        # Product Name
        self.product_name = QLineEdit()
        self.product_name.setPlaceholderText("Product Name")

        # Category
        self.category = QLineEdit()
        self.category.setPlaceholderText("Category")

        # Brand
        self.brand = QLineEdit()
        self.brand.setPlaceholderText("Brand")

        # HSN
        self.hsn = QLineEdit()
        self.hsn.setPlaceholderText("HSN Code")

        # GST
        self.gst = QLineEdit()
        self.gst.setPlaceholderText("GST %")

        # Purchase Price
        self.purchase_price = QLineEdit()
        self.purchase_price.setPlaceholderText("Purchase Price")

        # Selling Price
        self.selling_price = QLineEdit()
        self.selling_price.setPlaceholderText("Selling Price")

        # Stock
        self.stock = QLineEdit()
        self.stock.setPlaceholderText("Stock Quantity")

        # Save Button
        self.save_btn = QPushButton("Save Product")
        self.save_btn.clicked.connect(self.save_product)

        # Product Table
        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Product",
            "Category",
            "Brand",
            "Stock"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        # Layout
        layout.addWidget(QLabel("Product Management"))

        layout.addWidget(self.product_name)
        layout.addWidget(self.category)
        layout.addWidget(self.brand)
        layout.addWidget(self.hsn)
        layout.addWidget(self.gst)
        layout.addWidget(self.purchase_price)
        layout.addWidget(self.selling_price)
        layout.addWidget(self.stock)

        layout.addWidget(self.save_btn)

        layout.addWidget(self.table)

        self.setLayout(layout)

        self.load_products()

    def save_product(self):

        try:

            self.service.add_product(
                self.product_name.text(),
                self.category.text(),
                self.brand.text(),
                self.hsn.text(),
                float(self.gst.text() or 0),
                float(self.purchase_price.text() or 0),
                float(self.selling_price.text() or 0),
                int(self.stock.text() or 0)
            )

            QMessageBox.information(
                self,
                "Success",
                "Product Saved Successfully"
            )

            # Clear Fields
            self.product_name.clear()
            self.category.clear()
            self.brand.clear()
            self.hsn.clear()
            self.gst.clear()
            self.purchase_price.clear()
            self.selling_price.clear()
            self.stock.clear()

            # Reload Table
            self.load_products()

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    def load_products(self):

        products = self.service.get_all_products()

        self.table.setRowCount(len(products))

        for row, product in enumerate(products):

            self.table.setItem(
                row,
                0,
                QTableWidgetItem(str(product.product_id))
            )

            self.table.setItem(
                row,
                1,
                QTableWidgetItem(product.product_name or "")
            )

            self.table.setItem(
                row,
                2,
                QTableWidgetItem(product.category or "")
            )

            self.table.setItem(
                row,
                3,
                QTableWidgetItem(product.brand or "")
            )

            self.table.setItem(
                row,
                4,
                QTableWidgetItem(str(product.stock_quantity))
            )