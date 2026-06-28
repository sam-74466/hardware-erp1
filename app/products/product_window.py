# product_window.py

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QTextEdit,
    QPushButton,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame
)
from PySide6.QtGui import QColor

from app.products.product_service import ProductService
from services.hsn_master import get_categories, get_hsn, get_gst


class ProductWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = ProductService()
        self.selected_product_id = None

        self.setWindowTitle("📦 Product Management")
        self.resize(1100, 750)

        layout = QVBoxLayout()

        # ── Summary Cards ────────────────────────────────────────────────
        summary_row = QHBoxLayout()

        self.total_products = self._make_card(
            "Total Products", "0", "#1976D2"
        )
        self.low_stock_card = self._make_card(
            "Low Stock Items", "0", "#D32F2F"
        )
        self.stock_value_card = self._make_card(
            "Total Stock Value", "₹0.00", "#388E3C"
        )

        summary_row.addWidget(self.total_products)
        summary_row.addWidget(self.low_stock_card)
        summary_row.addWidget(self.stock_value_card)

        # ── Form ─────────────────────────────────────────────────────────
        form = QGridLayout()

        self.product_name = QLineEdit()
        self.product_name.setPlaceholderText("Product Name *")

        self.category = QComboBox()
        self.category.setEditable(True)
        self.category.addItem("")
        self.category.addItems(get_categories())

        self.brand = QLineEdit()
        self.brand.setPlaceholderText("Brand")

        self.unit = QComboBox()
        self.unit.addItems(["PCS", "KG", "BOX", "LTR", "MTR", "SET"])

        self.barcode = QLineEdit()
        self.barcode.setPlaceholderText("Barcode")

        self.hsn = QLineEdit()
        self.hsn.setPlaceholderText("HSN Code (auto)")
        self.hsn.setReadOnly(True)

        self.gst = QLineEdit()
        self.gst.setPlaceholderText("GST % (auto)")
        self.gst.setReadOnly(True)

        self.purchase_price = QLineEdit()
        self.purchase_price.setPlaceholderText("Purchase Price")

        self.selling_price = QLineEdit()
        self.selling_price.setPlaceholderText("Selling Price")

        self.stock = QLineEdit()
        self.stock.setPlaceholderText("Stock Quantity")

        self.min_stock_alert = QLineEdit()
        self.min_stock_alert.setPlaceholderText("Min Stock Alert")

        self.description = QTextEdit()
        self.description.setPlaceholderText("Description")
        self.description.setFixedHeight(60)

        form.addWidget(QLabel("Product Name"), 0, 0)
        form.addWidget(self.product_name, 0, 1)
        form.addWidget(QLabel("Category"), 0, 2)
        form.addWidget(self.category, 0, 3)

        form.addWidget(QLabel("Brand"), 1, 0)
        form.addWidget(self.brand, 1, 1)
        form.addWidget(QLabel("Unit"), 1, 2)
        form.addWidget(self.unit, 1, 3)

        form.addWidget(QLabel("Barcode"), 2, 0)
        form.addWidget(self.barcode, 2, 1)
        form.addWidget(QLabel("HSN Code"), 2, 2)
        form.addWidget(self.hsn, 2, 3)

        form.addWidget(QLabel("GST %"), 3, 0)
        form.addWidget(self.gst, 3, 1)
        form.addWidget(QLabel("Min Stock Alert"), 3, 2)
        form.addWidget(self.min_stock_alert, 3, 3)

        form.addWidget(QLabel("Purchase Price"), 4, 0)
        form.addWidget(self.purchase_price, 4, 1)
        form.addWidget(QLabel("Selling Price"), 4, 2)
        form.addWidget(self.selling_price, 4, 3)

        form.addWidget(QLabel("Stock Quantity"), 5, 0)
        form.addWidget(self.stock, 5, 1)

        form.addWidget(QLabel("Description"), 6, 0)
        form.addWidget(self.description, 6, 1, 1, 3)

        # ── Buttons ──────────────────────────────────────────────────────
        btn_row = QHBoxLayout()

        self.save_btn = QPushButton("💾 Save")
        self.update_btn = QPushButton("✏️ Update")
        self.delete_btn = QPushButton("🗑️ Delete")
        self.clear_btn = QPushButton("🧹 Clear")

        self.update_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)

        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.update_btn)
        btn_row.addWidget(self.delete_btn)
        btn_row.addWidget(self.clear_btn)

        # ── Search ───────────────────────────────────────────────────────
        search_row = QHBoxLayout()

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(
            "🔎 Search by name, brand, category, barcode, HSN..."
        )

        self.low_stock_btn = QPushButton("⚠️ Show Low Stock Only")
        self.low_stock_btn.setCheckable(True)

        search_row.addWidget(self.search_box)
        search_row.addWidget(self.low_stock_btn)

        # ── Table ────────────────────────────────────────────────────────
        self.table = QTableWidget()

        self.table.setColumnCount(10)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Product",
            "Category",
            "Brand",
            "Unit",
            "Stock",
            "Purchase ₹",
            "Selling ₹",
            "Margin %",
            "Stock Value ₹"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)

        layout.addLayout(summary_row)
        layout.addLayout(form)
        layout.addLayout(btn_row)
        layout.addLayout(search_row)
        layout.addWidget(self.table)

        self.setLayout(layout)

        self.save_btn.clicked.connect(self.save_product)
        self.update_btn.clicked.connect(self.update_product)
        self.delete_btn.clicked.connect(self.delete_product)
        self.clear_btn.clicked.connect(self.clear_form)
        self.search_box.textChanged.connect(self.search_products)
        self.low_stock_btn.toggled.connect(self.toggle_low_stock)
        self.table.cellClicked.connect(self.load_selected_product)

        self.category.currentTextChanged.connect(self.auto_fill_hsn_gst)

        self.load_products()

    def _make_card(self, title, value, color):

        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {color}; "
            f"border-radius: 8px; padding: 10px; }}"
        )

        v = QVBoxLayout()

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: white; font-size: 12px;")

        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(
            "color: white; font-size: 18px; font-weight: bold;"
        )

        v.addWidget(title_lbl)
        v.addWidget(value_lbl)

        card.setLayout(v)
        card.value_label = value_lbl

        return card

    def auto_fill_hsn_gst(self, category_text):

        category_text = category_text.strip()

        hsn = get_hsn(category_text)
        gst = get_gst(category_text) if hsn else ""

        self.hsn.setText(str(hsn))
        self.gst.setText(str(gst) if hsn else "")

    def _get_form_data(self):

        return {
            "product_name": self.product_name.text().strip(),
            "category": self.category.currentText().strip(),
            "brand": self.brand.text().strip(),
            "unit": self.unit.currentText(),
            "hsn_code": self.hsn.text().strip(),
            "gst_percent": float(self.gst.text() or 0),
            "purchase_price": float(self.purchase_price.text() or 0),
            "selling_price": float(self.selling_price.text() or 0),
            "stock_quantity": int(self.stock.text() or 0),
            "min_stock_alert": int(self.min_stock_alert.text() or 10),
            "description": self.description.toPlainText().strip(),
            "barcode": self.barcode.text().strip(),
        }

    def save_product(self):

        try:

            if not self.product_name.text().strip():
                QMessageBox.warning(self, "Validation", "Product Name is required")
                return

            self.service.add_product(**self._get_form_data())

            QMessageBox.information(
                self, "Success", "Product Saved Successfully"
            )

            self.clear_form()
            self.load_products()

        except Exception as e:

            QMessageBox.critical(self, "Error", str(e))

    def update_product(self):

        if not self.selected_product_id:
            return

        try:

            self.service.update_product(
                self.selected_product_id,
                **self._get_form_data()
            )

            QMessageBox.information(
                self, "Success", "Product Updated Successfully"
            )

            self.clear_form()
            self.load_products()

        except Exception as e:

            QMessageBox.critical(self, "Error", str(e))

    def delete_product(self):

        if not self.selected_product_id:
            return

        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this product?"
        )

        if confirm != QMessageBox.Yes:
            return

        self.service.delete_product(self.selected_product_id)

        self.clear_form()
        self.load_products()

    def clear_form(self):

        self.selected_product_id = None

        self.product_name.clear()
        self.category.setCurrentIndex(0)
        self.brand.clear()
        self.unit.setCurrentIndex(0)
        self.barcode.clear()
        self.hsn.clear()
        self.gst.clear()
        self.purchase_price.clear()
        self.selling_price.clear()
        self.stock.clear()
        self.min_stock_alert.clear()
        self.description.clear()

        self.update_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)

    def load_selected_product(self, row, column):

        product_id = int(self.table.item(row, 0).text())
        product = self.service.get_product_by_id(product_id)

        if not product:
            return

        self.selected_product_id = product.product_id

        self.product_name.setText(product.product_name or "")
        self.category.setCurrentText(product.category or "")
        self.brand.setText(product.brand or "")
        self.unit.setCurrentText(product.unit or "PCS")
        self.barcode.setText(product.barcode or "")
        self.hsn.setText(product.hsn_code or "")
        self.gst.setText(str(product.gst_percent or 0))
        self.purchase_price.setText(str(product.purchase_price or 0))
        self.selling_price.setText(str(product.selling_price or 0))
        self.stock.setText(str(product.stock_quantity or 0))
        self.min_stock_alert.setText(str(product.min_stock_alert or 10))
        self.description.setPlainText(product.description or "")

        self.update_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)

    def search_products(self, text):

        if text.strip():
            products = self.service.search_products(text.strip())
        else:
            products = self.service.get_all_products()

        self._populate_table(products)

    def toggle_low_stock(self, checked):

        if checked:
            products = self.service.get_low_stock_products()
        else:
            products = self.service.get_all_products()

        self._populate_table(products)

    def load_products(self):

        products = self.service.get_all_products()
        self._populate_table(products)

        self.total_products.value_label.setText(
            str(self.service.get_total_count())
        )

        self.low_stock_card.value_label.setText(
            str(self.service.get_low_stock_count())
        )

        total_value = sum(p.stock_value for p in products)

        self.stock_value_card.value_label.setText(
            f"₹{total_value:,.2f}"
        )

    def _populate_table(self, products):

        self.table.setSortingEnabled(False)

        self.table.setRowCount(len(products))

        for row, product in enumerate(products):

            self.table.setItem(
                row, 0, QTableWidgetItem(str(product.product_id))
            )

            self.table.setItem(
                row, 1, QTableWidgetItem(product.product_name or "")
            )

            self.table.setItem(
                row, 2, QTableWidgetItem(product.category or "")
            )

            self.table.setItem(
                row, 3, QTableWidgetItem(product.brand or "")
            )

            self.table.setItem(
                row, 4, QTableWidgetItem(product.unit or "")
            )

            stock_item = QTableWidgetItem(str(product.stock_quantity))

            if product.is_low_stock:
                stock_item.setForeground(QColor("#D32F2F"))

            self.table.setItem(row, 5, stock_item)

            self.table.setItem(
                row, 6,
                QTableWidgetItem(f"₹{float(product.purchase_price or 0):,.2f}")
            )

            self.table.setItem(
                row, 7,
                QTableWidgetItem(f"₹{float(product.selling_price or 0):,.2f}")
            )

            self.table.setItem(
                row, 8, QTableWidgetItem(f"{product.profit_margin:.2f}%")
            )

            self.table.setItem(
                row, 9,
                QTableWidgetItem(f"₹{product.stock_value:,.2f}")
            )

        self.table.setSortingEnabled(True)