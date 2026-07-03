from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QCheckBox, QFrame, QSplitter,
    QScrollArea, QAbstractItemView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from app.auth.user_service import UserService

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QLabel#page_title {{ font-size: 17px; font-weight: bold; }}
QLabel#section_label {{
    font-size: 10px; font-weight: bold; color: {TEXT_SUB};
    letter-spacing: 2px; padding-top: 8px;
}}
QLabel#field_label {{ font-size: 12px; color: {TEXT_SUB}; padding-top: 4px; }}
QLineEdit, QComboBox {{
    background-color: {SURFACE}; color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px; padding: 7px 10px; font-size: 13px;
}}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid {PRIMARY}; }}
QCheckBox {{ color: {TEXT_MAIN}; spacing: 8px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 3px; background: {SURFACE};
}}
QCheckBox::indicator:checked {{ background: {PRIMARY}; border: 1px solid {PRIMARY}; }}
QPushButton {{ border-radius: 6px; padding: 9px 18px; font-size: 13px; font-weight: 500; }}
QPushButton#btn_save {{ background-color: {PRIMARY}; color: white; border: none; }}
QPushButton#btn_save:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_update {{ background-color: #0d7a3e; color: white; border: none; }}
QPushButton#btn_update:hover {{ background-color: #0a6232; }}
QPushButton#btn_delete {{ background-color: #7f1d1d; color: #fca5a5; border: 1px solid {DANGER}; }}
QPushButton#btn_delete:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_clear {{
    background-color: transparent; color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_clear:hover {{ background-color: {SURFACE_LIGHT}; color: {TEXT_MAIN}; }}
QPushButton:disabled {{ opacity: 0.4; }}
QTableWidget {{
    background-color: {SURFACE}; color: {TEXT_MAIN};
    border: none; gridline-color: {SURFACE_LIGHT};
    font-size: 12px; alternate-background-color: {SURFACE_MID};
}}
QTableWidget::item {{ padding: 6px 10px; }}
QTableWidget::item:selected {{ background-color: {PRIMARY}; color: white; }}
QHeaderView::section {{
    background-color: {SURFACE_MID}; color: {TEXT_SUB};
    font-size: 10px; font-weight: bold; letter-spacing: 1px;
    padding: 8px 10px; border: none;
    border-bottom: 1px solid {SURFACE_LIGHT};
}}
QSplitter::handle {{ background-color: {SURFACE_LIGHT}; width: 2px; }}
QScrollBar:vertical {{ background: {SURFACE}; width: 6px; border-radius: 3px; }}
QScrollBar::handle:vertical {{ background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _lbl(text, kind="field_label"):
    l = QLabel(text)
    l.setObjectName(kind)
    return l


def _div():
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"background:{SURFACE_LIGHT}; max-height:1px;")
    return f


class UserManagementWindow(QWidget):

    COLUMNS = [
        ("ID",         45),
        ("Username",  140),
        ("Full Name", 170),
        ("Role",       80),
        ("Active",     70),
        ("Last Login", 140),
    ]

    def __init__(self, current_user=None):
        super().__init__()
        self.service      = UserService()
        self.current_user = current_user
        self.selected_id: int | None = None

        self.setWindowTitle("User Management — Admin Panel")
        self.resize(1000, 640)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("👥  User Management")
        title.setObjectName("page_title")
        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color:{TEXT_SUB}; font-size:12px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.count_lbl)
        root.addLayout(header)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)
        splitter.addWidget(self._build_form())
        splitter.addWidget(self._build_table())
        splitter.setSizes([320, 680])
        root.addWidget(splitter)

        self.load_users()

    def _build_form(self) -> QWidget:
        outer = QWidget()
        ol = QVBoxLayout(outer)
        ol.setContentsMargins(0, 0, 0, 0)
        ol.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        fw = QWidget()
        form = QVBoxLayout(fw)
        form.setContentsMargins(14, 14, 14, 14)
        form.setSpacing(4)

        form.addWidget(_lbl("USER DETAILS", "section_label"))
        form.addWidget(_div())

        form.addWidget(_lbl("Username *"))
        self.f_username = QLineEdit()
        self.f_username.setPlaceholderText("e.g. ravi_sales")
        form.addWidget(self.f_username)

        form.addWidget(_lbl("Full Name"))
        self.f_fullname = QLineEdit()
        self.f_fullname.setPlaceholderText("e.g. Ravi Pawar")
        form.addWidget(self.f_fullname)

        form.addWidget(_lbl("Role"))
        self.f_role = QComboBox()
        self.f_role.addItems(["user", "admin"])
        form.addWidget(self.f_role)

        self.f_active = QCheckBox("Account Active")
        self.f_active.setChecked(True)
        form.addWidget(self.f_active)

        form.addWidget(_lbl("PASSWORD", "section_label"))
        form.addWidget(_div())

        form.addWidget(_lbl("Password  (leave blank when editing to keep current)"))
        self.f_password = QLineEdit()
        self.f_password.setEchoMode(QLineEdit.Password)
        self.f_password.setPlaceholderText("Enter password")
        form.addWidget(self.f_password)

        form.addWidget(_lbl("Confirm Password"))
        self.f_password2 = QLineEdit()
        self.f_password2.setEchoMode(QLineEdit.Password)
        self.f_password2.setPlaceholderText("Re-enter password")
        form.addWidget(self.f_password2)

        form.addStretch()
        scroll.setWidget(fw)

        btn_bar = QWidget()
        bl = QVBoxLayout(btn_bar)
        bl.setContentsMargins(14, 8, 14, 0)
        bl.setSpacing(6)

        self.btn_save = QPushButton("➕  Add User")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(40)
        self.btn_save.clicked.connect(self._add_user)

        self.btn_update = QPushButton("✏️  Update User")
        self.btn_update.setObjectName("btn_update")
        self.btn_update.setMinimumHeight(40)
        self.btn_update.setEnabled(False)
        self.btn_update.clicked.connect(self._update_user)

        row = QHBoxLayout()
        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setObjectName("btn_delete")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self._delete_user)

        self.btn_clear = QPushButton("↩  Clear")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.clear_form)

        row.addWidget(self.btn_delete)
        row.addWidget(self.btn_clear)

        bl.addWidget(self.btn_save)
        bl.addWidget(self.btn_update)
        bl.addLayout(row)

        ol.addWidget(scroll)
        ol.addWidget(btn_bar)
        return outer

    def _build_table(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.COLUMNS])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.cellClicked.connect(self._on_row_click)

        hh = self.table.horizontalHeader()
        for i, (_, w) in enumerate(self.COLUMNS):
            hh.setSectionResizeMode(i, QHeaderView.Interactive)
            self.table.setColumnWidth(i, w)

        layout.addWidget(self.table)
        return panel

    def load_users(self):
        users = self.service.get_all_users()
        self.table.setRowCount(len(users))
        for row, u in enumerate(users):
            last = u.last_login.strftime("%d-%m-%Y %H:%M") if u.last_login else "Never"
            vals = [
                str(u.user_id),
                u.username,
                u.full_name or "",
                u.role,
                "✅" if u.is_active else "❌",
                last,
            ]
            for col, val in enumerate(vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 3:
                    item.setForeground(QColor(WARNING if u.role == "admin" else SUCCESS))
                if col == 4:
                    item.setForeground(QColor(SUCCESS if u.is_active else DANGER))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, 34)
        self.count_lbl.setText(f"{len(users)} user{'s' if len(users) != 1 else ''}")

    def _on_row_click(self, row, _col):
        try:
            uid = int(self.table.item(row, 0).text())
            self.selected_id = uid
            u = self.service.get_user_by_id(uid)
            if not u:
                return
            self.f_username.setText(u.username)
            self.f_fullname.setText(u.full_name or "")
            idx = self.f_role.findText(u.role)
            if idx >= 0:
                self.f_role.setCurrentIndex(idx)
            self.f_active.setChecked(u.is_active)
            self.f_password.clear()
            self.f_password2.clear()
            self.btn_save.setEnabled(False)
            self.btn_update.setEnabled(True)
            self.btn_delete.setEnabled(True)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _validate(self) -> bool:
        if not self.f_username.text().strip():
            QMessageBox.warning(self, "Validation", "Username is required!")
            return False
        p1 = self.f_password.text().strip()
        p2 = self.f_password2.text().strip()
        if p1 and p1 != p2:
            QMessageBox.warning(self, "Mismatch", "Passwords do not match!")
            return False
        return True

    def _add_user(self):
        if not self._validate():
            return
        if not self.f_password.text().strip():
            QMessageBox.warning(self, "Required", "Password is required for new user!")
            return
        try:
            self.service.add_user(
                username  = self.f_username.text(),
                password  = self.f_password.text(),
                full_name = self.f_fullname.text(),
                role      = self.f_role.currentText(),
            )
            QMessageBox.information(
                self, "Added",
                f"✅ User '{self.f_username.text()}' created!"
            )
            self.clear_form()
            self.load_users()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _update_user(self):
        if not self.selected_id or not self._validate():
            return
        try:
            self.service.update_user(
                user_id   = self.selected_id,
                username  = self.f_username.text(),
                full_name = self.f_fullname.text(),
                role      = self.f_role.currentText(),
                is_active = self.f_active.isChecked(),
                password  = self.f_password.text(),
            )
            QMessageBox.information(self, "Updated", "✅ User updated successfully!")
            self.clear_form()
            self.load_users()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _delete_user(self):
        if not self.selected_id:
            return
        name = self.f_username.text()
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete user '{name}'?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.delete_user(self.selected_id)
                self.clear_form()
                self.load_users()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def clear_form(self):
        self.selected_id = None
        self.f_username.clear()
        self.f_fullname.clear()
        self.f_password.clear()
        self.f_password2.clear()
        self.f_role.setCurrentIndex(0)
        self.f_active.setChecked(True)
        self.btn_save.setEnabled(True)
        self.btn_update.setEnabled(False)
        self.btn_delete.setEnabled(False)
        self.f_username.setFocus()