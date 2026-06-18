import sys
from PySide6.QtWidgets import QApplication
from app.products.product_window import ProductWindow

app = QApplication(sys.argv)

window = ProductWindow()
window.show()

sys.exit(app.exec())