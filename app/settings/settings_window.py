from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox
)

from app.settings.settings_service import SettingsService


class SettingsWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = SettingsService()

        self.setWindowTitle("⚙ Settings")
        self.resize(400, 300)

        layout = QVBoxLayout()

        # Company Name
        layout.addWidget(QLabel("Company Name"))
        self.company_name = QLineEdit()
        layout.addWidget(self.company_name)

        # Admin ID
        layout.addWidget(QLabel("Admin ID"))
        self.admin_id = QLineEdit()
        layout.addWidget(self.admin_id)

        # Password
        layout.addWidget(QLabel("Password"))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password)

        # Save Button
        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        self.setLayout(layout)

        self.load_settings()

    def load_settings(self):
        setting = self.service.get_admin()

        if setting:
            self.company_name.setText(
                setting.company_name or ""
            )

            self.admin_id.setText(
                setting.admin_id or ""
            )

            self.password.setText(
                setting.admin_password or ""
            )

    def save_settings(self):
        self.service.update_settings(
            self.company_name.text(),
            self.admin_id.text(),
            self.password.text()
        )

        QMessageBox.information(
            self,
            "Success",
            "Settings Saved Successfully"
        )