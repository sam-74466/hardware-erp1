from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QMessageBox
)

from app.settings.settings_service import SettingsService
from app.main_window import MainWindow


class LoginWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = SettingsService()

        self.setWindowTitle("ERP Login")
        self.resize(300, 200)

        layout = QVBoxLayout()

        layout.addWidget(QLabel("Admin ID"))

        self.id_input = QLineEdit()
        layout.addWidget(self.id_input)

        layout.addWidget(QLabel("Password"))

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.login)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def login(self):

        admin = self.id_input.text()
        password = self.password_input.text()

        if self.service.verify_login(
                admin,
                password):

            self.main = MainWindow()
            self.main.show()

            self.close()

        else:
            QMessageBox.warning(
                self,
                "Error",
                "Invalid ID or Password"
            )