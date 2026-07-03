from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon

from app.auth.user_service import UserService

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
DANGER        = "#EF4444"

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
}}
QFrame#login_card {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 14px;
}}
QLabel#app_title {{
    font-size: 26px;
    font-weight: bold;
    color: {TEXT_MAIN};
}}
QLabel#app_sub {{
    font-size: 11px;
    color: {TEXT_SUB};
    letter-spacing: 3px;
}}
QLabel#field_label {{
    font-size: 12px;
    color: {TEXT_SUB};
    padding-top: 6px;
}}
QLabel#error_label {{
    font-size: 12px;
    color: {DANGER};
    padding: 4px 0;
}}
QLineEdit {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 14px;
}}
QLineEdit:focus {{ border: 1px solid {PRIMARY}; }}
QPushButton#btn_login {{
    background-color: {PRIMARY};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px;
    font-size: 15px;
    font-weight: bold;
}}
QPushButton#btn_login:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_login:pressed {{ background-color: #1e40af; }}
"""


class LoginWindow(QWidget):

    login_success = Signal(object)   # emits User object

    def __init__(self):
        super().__init__()

        # create users table + default admin if needed
        self._svc = UserService()
        self._svc.create_default_admin()

        self.setWindowTitle("Pawar Hardware ERP — Login")
        self.setFixedSize(440, 540)
        self.setStyleSheet(STYLESHEET)

        try:
            self.setWindowIcon(QIcon("assets/app_icon.ico"))
        except Exception:
            pass

        root = QVBoxLayout(self)
        root.setContentsMargins(48, 48, 48, 48)
        root.setSpacing(0)
        root.setAlignment(Qt.AlignCenter)

        # Logo
        logo_row = QHBoxLayout()
        logo_row.setAlignment(Qt.AlignCenter)
        logo = QLabel("🔩")
        logo.setFixedSize(76, 76)
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet(f"""
            font-size: 40px;
            background: {PRIMARY};
            border-radius: 18px;
        """)
        logo_row.addWidget(logo)
        root.addLayout(logo_row)
        root.addSpacing(16)

        title = QLabel("Pawar Hardware")
        title.setObjectName("app_title")
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        sub = QLabel("ERP  SYSTEM")
        sub.setObjectName("app_sub")
        sub.setAlignment(Qt.AlignCenter)
        root.addWidget(sub)

        root.addSpacing(32)

        # Card
        card = QFrame()
        card.setObjectName("login_card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(28, 24, 28, 28)
        cl.setSpacing(6)

        cl.addWidget(self._field_lbl("Username"))
        self.f_username = QLineEdit()
        self.f_username.setPlaceholderText("Enter username")
        self.f_username.returnPressed.connect(self._do_login)
        cl.addWidget(self.f_username)

        cl.addWidget(self._field_lbl("Password"))
        self.f_password = QLineEdit()
        self.f_password.setPlaceholderText("Enter password")
        self.f_password.setEchoMode(QLineEdit.Password)
        self.f_password.returnPressed.connect(self._do_login)
        cl.addWidget(self.f_password)

        self.error_lbl = QLabel("")
        self.error_lbl.setObjectName("error_label")
        self.error_lbl.setAlignment(Qt.AlignCenter)
        self.error_lbl.hide()
        cl.addWidget(self.error_lbl)

        cl.addSpacing(10)

        self.btn_login = QPushButton("🔓  Login")
        self.btn_login.setObjectName("btn_login")
        self.btn_login.setMinimumHeight(46)
        self.btn_login.clicked.connect(self._do_login)
        cl.addWidget(self.btn_login)

        root.addWidget(card)
        root.addSpacing(16)

        hint = QLabel("pawar_hardware ")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet(f"color: {TEXT_SUB}; font-size: 11px;")
        root.addWidget(hint)

        self.f_username.setFocus()

    @staticmethod
    def _field_lbl(text: str) -> QLabel:
        l = QLabel(text)
        l.setObjectName("field_label")
        return l

    def _do_login(self):
        username = self.f_username.text().strip()
        password = self.f_password.text().strip()

        if not username or not password:
            self._show_error("Please enter username and password")
            return

        self.btn_login.setEnabled(False)
        self.btn_login.setText("Logging in…")

        user = self._svc.login(username, password)

        self.btn_login.setEnabled(True)
        self.btn_login.setText("🔓  Login")

        if user:
            self.error_lbl.hide()
            self.login_success.emit(user)
        else:
            self._show_error("❌  Invalid username or password")
            self.f_password.clear()
            self.f_password.setFocus()

    def _show_error(self, msg: str):
        self.error_lbl.setText(msg)
        self.error_lbl.show()