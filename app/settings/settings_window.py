from __future__ import annotations

import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTabWidget, QFrame, QScrollArea,
    QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit,
    QFileDialog,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from app.settings.settings_service import SettingsService

SURFACE       = "#0F172A"
SURFACE_MID   = "#1E293B"
SURFACE_LIGHT = "#334155"
PRIMARY       = "#2563EB"
PRIMARY_DIM   = "#1D4ED8"
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
TEXT_ACCENT   = "#38BDF8"
SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"

PAYMENT_MODES = ["Cash", "UPI", "Card", "Bank Transfer", "Cheque", "Credit"]

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QTabWidget::pane {{
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
    background: {SURFACE_MID};
}}
QTabBar::tab {{
    background: {SURFACE};
    color: {TEXT_SUB};
    padding: 10px 20px;
    border: none;
    font-size: 12px;
    font-weight: 500;
}}
QTabBar::tab:selected {{
    background: {SURFACE_MID};
    color: {TEXT_MAIN};
    border-bottom: 2px solid {PRIMARY};
    font-weight: bold;
}}
QTabBar::tab:hover {{ color: {TEXT_MAIN}; }}
QLabel#page_title {{
    font-size: 17px; font-weight: bold; color: {TEXT_MAIN};
}}
QLabel#section_label {{
    font-size: 10px; font-weight: bold; color: {TEXT_SUB};
    letter-spacing: 2px; padding-top: 10px;
}}
QLabel#field_label {{
    font-size: 12px; color: {TEXT_SUB}; padding-top: 2px;
}}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QTextEdit:focus {{
    border: 1px solid {PRIMARY};
}}
QCheckBox {{
    color: {TEXT_MAIN};
    font-size: 13px;
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 3px;
    background: {SURFACE};
}}
QCheckBox::indicator:checked {{
    background: {PRIMARY};
    border: 1px solid {PRIMARY};
}}
QPushButton {{
    border-radius: 6px; padding: 9px 18px;
    font-size: 13px; font-weight: 500;
}}
QPushButton#btn_save {{
    background-color: {PRIMARY}; color: white; border: none;
}}
QPushButton#btn_save:hover {{ background-color: {PRIMARY_DIM}; }}
QPushButton#btn_danger {{
    background-color: #7f1d1d; color: #fca5a5; border: 1px solid {DANGER};
}}
QPushButton#btn_danger:hover {{ background-color: {DANGER}; color: white; }}
QPushButton#btn_success {{
    background-color: #0d7a3e; color: white; border: none;
}}
QPushButton#btn_success:hover {{ background-color: #0a6232; }}
QPushButton#btn_neutral {{
    background-color: transparent; color: {TEXT_SUB};
    border: 1px solid {SURFACE_LIGHT};
}}
QPushButton#btn_neutral:hover {{ background-color: {SURFACE_LIGHT}; color: {TEXT_MAIN}; }}
QFrame#section_card {{
    background: {SURFACE};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
}}
QScrollBar:vertical {{ background: {SURFACE}; width: 6px; border-radius: 3px; }}
QScrollBar::handle:vertical {{ background: {SURFACE_LIGHT}; border-radius: 3px; min-height: 20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""


def _lbl(text: str, kind: str = "field_label") -> QLabel:
    l = QLabel(text)
    l.setObjectName(kind)
    return l


def _divider() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.HLine)
    line.setStyleSheet(f"background-color: {SURFACE_LIGHT}; max-height: 1px;")
    return line


def _section(title: str) -> QLabel:
    l = QLabel(title)
    l.setObjectName("section_label")
    return l


class SettingsWindow(QWidget):

    def __init__(self, current_user=None):
        super().__init__()

        self.current_user = current_user
        self.service = SettingsService()
        self.setWindowTitle("Settings — Pawar Hardware ERP")
        self.resize(820, 680)
        self.setStyleSheet(STYLESHEET)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(14)

        # Header
        header = QHBoxLayout()
        title = QLabel("⚙️  Settings")
        title.setObjectName("page_title")
        header.addWidget(title)
        header.addStretch()
        self.btn_save_all = QPushButton("💾  Save All Settings")
        self.btn_save_all.setObjectName("btn_save")
        self.btn_save_all.setMinimumHeight(38)
        self.btn_save_all.clicked.connect(self.save_all)
        header.addWidget(self.btn_save_all)
        root.addLayout(header)

        root.addWidget(_divider())

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.addTab(self._tab_company(),   "🏢  Company")
        self.tabs.addTab(self._tab_invoice(),   "🖨  Invoice")
        self.tabs.addTab(self._tab_finance(),   "💰  Finance")
        self.tabs.addTab(self._tab_inventory(), "📦  Inventory")
        self.tabs.addTab(self._tab_loyalty(),   "🎁  Loyalty")
        self.tabs.addTab(self._tab_security(),  "🔐  Security")
        self.tabs.addTab(self._tab_database(),  "🗄  Database")
        root.addWidget(self.tabs)

        self.load_settings()

    # ── TAB BUILDERS ──────────────────────────────────────────────────────────

    def _scrollable(self, inner: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        return scroll

    def _tab_company(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("BUSINESS IDENTITY"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Company Name"))
        self.f_company_name = QLineEdit()
        self.f_company_name.setPlaceholderText("e.g. Pawar Hardware")
        form.addWidget(self.f_company_name)

        form.addWidget(_lbl("GST Number"))
        self.f_company_gst = QLineEdit()
        self.f_company_gst.setPlaceholderText("e.g. 27AABCP1234Z1Z5")
        form.addWidget(self.f_company_gst)

        form.addWidget(_section("CONTACT"))
        form.addWidget(_divider())

        row_contact = QHBoxLayout()
        col_ph = QVBoxLayout()
        col_ph.addWidget(_lbl("Phone"))
        self.f_company_phone = QLineEdit()
        self.f_company_phone.setPlaceholderText("+91 98765 43210")
        col_ph.addWidget(self.f_company_phone)

        col_em = QVBoxLayout()
        col_em.addWidget(_lbl("Email"))
        self.f_company_email = QLineEdit()
        self.f_company_email.setPlaceholderText("info@pawarhardware.com")
        col_em.addWidget(self.f_company_email)

        row_contact.addLayout(col_ph)
        row_contact.addLayout(col_em)
        form.addLayout(row_contact)

        form.addWidget(_lbl("Website"))
        self.f_company_website = QLineEdit()
        self.f_company_website.setPlaceholderText("www.pawarhardware.com")
        form.addWidget(self.f_company_website)

        form.addWidget(_section("ADDRESS"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Full Address"))
        self.f_company_address = QTextEdit()
        self.f_company_address.setFixedHeight(80)
        self.f_company_address.setPlaceholderText("Street, City, State – PIN")
        form.addWidget(self.f_company_address)

        form.addStretch()
        return self._scrollable(w)

    def _tab_invoice(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("NUMBERING"))
        form.addWidget(_divider())

        row_prefix = QHBoxLayout()
        col_inv = QVBoxLayout()
        col_inv.addWidget(_lbl("Invoice Prefix"))
        self.f_invoice_prefix = QLineEdit()
        self.f_invoice_prefix.setPlaceholderText("INV")
        col_inv.addWidget(self.f_invoice_prefix)

        col_qt = QVBoxLayout()
        col_qt.addWidget(_lbl("Quotation Prefix"))
        self.f_quotation_prefix = QLineEdit()
        self.f_quotation_prefix.setPlaceholderText("QT")
        col_qt.addWidget(self.f_quotation_prefix)

        row_prefix.addLayout(col_inv)
        row_prefix.addLayout(col_qt)
        form.addLayout(row_prefix)

        form.addWidget(_section("PRINT OPTIONS"))
        form.addWidget(_divider())

        self.f_show_gst   = QCheckBox("Show GST breakdown on invoice")
        self.f_show_logo  = QCheckBox("Show logo on printed invoice")
        form.addWidget(self.f_show_gst)
        form.addWidget(self.f_show_logo)

        form.addWidget(_section("FOOTER & TERMS"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Invoice Footer Message"))
        self.f_invoice_footer = QTextEdit()
        self.f_invoice_footer.setFixedHeight(70)
        self.f_invoice_footer.setPlaceholderText("Thank you for your business!")
        form.addWidget(self.f_invoice_footer)

        form.addWidget(_lbl("Terms & Conditions"))
        self.f_terms = QTextEdit()
        self.f_terms.setFixedHeight(90)
        self.f_terms.setPlaceholderText("Goods once sold will not be taken back…")
        form.addWidget(self.f_terms)

        form.addStretch()
        return self._scrollable(w)

    def _tab_finance(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("DEFAULTS"))
        form.addWidget(_divider())

        row_fin = QHBoxLayout()
        col_gst = QVBoxLayout()
        col_gst.addWidget(_lbl("Default GST %"))
        self.f_default_gst = QDoubleSpinBox()
        self.f_default_gst.setRange(0, 28)
        self.f_default_gst.setDecimals(0)
        self.f_default_gst.setSuffix(" %")
        col_gst.addWidget(self.f_default_gst)

        col_cur = QVBoxLayout()
        col_cur.addWidget(_lbl("Currency Symbol"))
        self.f_currency = QLineEdit()
        self.f_currency.setPlaceholderText("₹")
        self.f_currency.setMaxLength(3)
        col_cur.addWidget(self.f_currency)

        row_fin.addLayout(col_gst)
        row_fin.addLayout(col_cur)
        form.addLayout(row_fin)

        form.addWidget(_lbl("Default Payment Mode"))
        self.f_default_payment = QComboBox()
        self.f_default_payment.addItems(PAYMENT_MODES)
        form.addWidget(self.f_default_payment)

        form.addStretch()
        return self._scrollable(w)

    def _tab_inventory(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("STOCK ALERTS"))
        form.addWidget(_divider())

        self.f_enable_alerts = QCheckBox("Enable low stock alerts")
        form.addWidget(self.f_enable_alerts)

        form.addWidget(_lbl("Default Low Stock Threshold"))
        self.f_low_stock = QSpinBox()
        self.f_low_stock.setRange(0, 9999)
        self.f_low_stock.setSuffix(" units")
        form.addWidget(self.f_low_stock)

        form.addStretch()
        return self._scrollable(w)

    def _tab_loyalty(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("LOYALTY POINTS"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Points awarded per ₹1000 spent"))
        self.f_loyalty_points = QSpinBox()
        self.f_loyalty_points.setRange(0, 100)
        self.f_loyalty_points.setSuffix(" pts")
        form.addWidget(self.f_loyalty_points)

        form.addWidget(_lbl("Minimum points required to redeem"))
        self.f_loyalty_min = QSpinBox()
        self.f_loyalty_min.setRange(0, 99999)
        self.f_loyalty_min.setSuffix(" pts")
        form.addWidget(self.f_loyalty_min)

        form.addStretch()
        return self._scrollable(w)

    def _tab_security(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(6)

        form.addWidget(_section("ADMIN ACCOUNT"))
        form.addWidget(_divider())

        form.addWidget(_lbl("Admin Username"))
        self.f_admin_id = QLineEdit()
        form.addWidget(self.f_admin_id)

        row_pass = QHBoxLayout()
        col_new = QVBoxLayout()
        col_new.addWidget(_lbl("New Password"))
        self.f_password = QLineEdit()
        self.f_password.setEchoMode(QLineEdit.Password)
        self.f_password.setPlaceholderText("Enter new password")
        col_new.addWidget(self.f_password)

        col_conf = QVBoxLayout()
        col_conf.addWidget(_lbl("Confirm Password"))
        self.f_password_confirm = QLineEdit()
        self.f_password_confirm.setEchoMode(QLineEdit.Password)
        self.f_password_confirm.setPlaceholderText("Re-enter password")
        col_conf.addWidget(self.f_password_confirm)

        row_pass.addLayout(col_new)
        row_pass.addLayout(col_conf)
        form.addLayout(row_pass)

        form.addWidget(_section("PIN LOCK"))
        form.addWidget(_divider())

        self.f_pin_enabled = QCheckBox("Enable PIN lock on app startup")
        form.addWidget(self.f_pin_enabled)

        form.addWidget(_lbl("App PIN (4–6 digits)"))
        self.f_pin = QLineEdit()
        self.f_pin.setEchoMode(QLineEdit.Password)
        self.f_pin.setPlaceholderText("e.g. 1234")
        self.f_pin.setMaxLength(6)
        form.addWidget(self.f_pin)

        form.addStretch()
        return self._scrollable(w)

    def _tab_database(self) -> QWidget:
        w = QWidget()
        form = QVBoxLayout(w)
        form.setContentsMargins(20, 16, 20, 16)
        form.setSpacing(12)

        form.addWidget(_section("BACKUP & RESTORE"))
        form.addWidget(_divider())

        backup_info = QLabel(
            "Backup saves your entire database to a .db file in the /backups folder.\n"
            "Restore replaces the current database with a chosen backup file."
        )
        backup_info.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        backup_info.setWordWrap(True)
        form.addWidget(backup_info)

        btn_backup = QPushButton("💾  Backup Database Now")
        btn_backup.setObjectName("btn_success")
        btn_backup.setMinimumHeight(38)
        btn_backup.clicked.connect(self._backup_db)
        form.addWidget(btn_backup)

        btn_restore = QPushButton("📂  Restore from Backup")
        btn_restore.setObjectName("btn_neutral")
        btn_restore.setMinimumHeight(38)
        btn_restore.clicked.connect(self._restore_db)
        form.addWidget(btn_restore)

        form.addWidget(_divider())
        form.addWidget(_section("EXPORT DATA"))
        form.addWidget(_divider())

        export_info = QLabel(
            "Export all Products, Customers, Sales and Suppliers to an Excel file."
        )
        export_info.setStyleSheet(f"color: {TEXT_SUB}; font-size: 12px;")
        form.addWidget(export_info)

        btn_export = QPushButton("📊  Export All Data to Excel")
        btn_export.setObjectName("btn_success")
        btn_export.setMinimumHeight(38)
        btn_export.clicked.connect(self._export_excel)
        form.addWidget(btn_export)

        form.addWidget(_divider())
        form.addWidget(_section("DANGER ZONE"))
        form.addWidget(_divider())

        danger_info = QLabel("⚠️  These actions are irreversible!")
        danger_info.setStyleSheet(f"color: {DANGER}; font-size: 12px; font-weight: bold;")
        form.addWidget(danger_info)

        btn_open_backup = QPushButton("📁  Open Backups Folder")
        btn_open_backup.setObjectName("btn_neutral")
        btn_open_backup.setMinimumHeight(36)
        btn_open_backup.clicked.connect(lambda: self._open_folder("backups"))
        form.addWidget(btn_open_backup)

        btn_open_export = QPushButton("📁  Open Exports Folder")
        btn_open_export.setObjectName("btn_neutral")
        btn_open_export.setMinimumHeight(36)
        btn_open_export.clicked.connect(lambda: self._open_folder("exports"))
        form.addWidget(btn_open_export)

        form.addStretch()
        return self._scrollable(w)

    # ── LOAD / SAVE ───────────────────────────────────────────────────────────

    def load_settings(self):
        s = self.service.get_settings()
        if not s:
            return

        # Company
        self.f_company_name.setText(s.company_name or "")
        self.f_company_gst.setText(s.company_gst or "")
        self.f_company_phone.setText(s.company_phone or "")
        self.f_company_email.setText(s.company_email or "")
        self.f_company_website.setText(s.company_website or "")
        self.f_company_address.setPlainText(s.company_address or "")

        # Invoice
        self.f_invoice_prefix.setText(s.invoice_prefix or "INV")
        self.f_quotation_prefix.setText(s.quotation_prefix or "QT")
        self.f_show_gst.setChecked(bool(s.show_gst_breakdown))
        self.f_show_logo.setChecked(bool(s.show_logo_on_print))
        self.f_invoice_footer.setPlainText(s.invoice_footer or "")
        self.f_terms.setPlainText(s.terms_conditions or "")

        # Finance
        self.f_default_gst.setValue(float(s.default_gst_percent or 18))
        self.f_currency.setText(s.currency_symbol or "₹")
        idx = self.f_default_payment.findText(s.default_payment_mode or "Cash")
        if idx >= 0:
            self.f_default_payment.setCurrentIndex(idx)

        # Inventory
        self.f_enable_alerts.setChecked(bool(s.enable_stock_alerts))
        self.f_low_stock.setValue(int(s.low_stock_threshold or 10))

        # Loyalty
        self.f_loyalty_points.setValue(int(s.loyalty_points_per_1000 or 1))
        self.f_loyalty_min.setValue(int(s.loyalty_min_redeem or 100))

        # Security — never pre-fill hashed password/PIN into the fields
        self.f_admin_id.setText(s.admin_id or "")
        self.f_password.clear()
        self.f_password.setPlaceholderText("Leave blank to keep current password")
        self.f_password_confirm.clear()
        self.f_pin_enabled.setChecked(bool(s.pin_lock_enabled))
        self.f_pin.clear()
        self.f_pin.setPlaceholderText("Leave blank to keep current PIN")

    def save_all(self):
        # Password match check
        new_pass  = self.f_password.text().strip()
        conf_pass = self.f_password_confirm.text().strip()
        if new_pass and new_pass != conf_pass:
            QMessageBox.warning(
                self, "Password Mismatch",
                "New password and confirm password do not match!"
            )
            self.tabs.setCurrentIndex(5)
            return

        # PIN validation
        pin = self.f_pin.text().strip()
        if self.f_pin_enabled.isChecked() and pin and not pin.isdigit():
            QMessageBox.warning(self, "Invalid PIN", "PIN must contain digits only!")
            return

        try:
            update_kwargs = dict(
                # Company
                company_name     = self.f_company_name.text().strip(),
                company_gst      = self.f_company_gst.text().strip(),
                company_phone    = self.f_company_phone.text().strip(),
                company_email    = self.f_company_email.text().strip(),
                company_website  = self.f_company_website.text().strip(),
                company_address  = self.f_company_address.toPlainText().strip(),
                # Invoice
                invoice_prefix     = self.f_invoice_prefix.text().strip() or "INV",
                quotation_prefix   = self.f_quotation_prefix.text().strip() or "QT",
                show_gst_breakdown = self.f_show_gst.isChecked(),
                show_logo_on_print = self.f_show_logo.isChecked(),
                invoice_footer     = self.f_invoice_footer.toPlainText().strip(),
                terms_conditions   = self.f_terms.toPlainText().strip(),
                # Finance
                default_gst_percent  = self.f_default_gst.value(),
                currency_symbol      = self.f_currency.text().strip() or "₹",
                default_payment_mode = self.f_default_payment.currentText(),
                # Inventory
                enable_stock_alerts = self.f_enable_alerts.isChecked(),
                low_stock_threshold = self.f_low_stock.value(),
                # Loyalty
                loyalty_points_per_1000 = self.f_loyalty_points.value(),
                loyalty_min_redeem      = self.f_loyalty_min.value(),
                # Security
                admin_id         = self.f_admin_id.text().strip(),
                pin_lock_enabled = self.f_pin_enabled.isChecked(),
            )
            # Only send password/PIN if the user actually typed a new one —
            # the service will hash it; blank means "keep existing value"
            if new_pass:
                update_kwargs["admin_password"] = new_pass
            if pin:
                update_kwargs["app_pin"] = pin

            self.service.update_settings(**update_kwargs)
            QMessageBox.information(self, "Saved", "✅ All settings saved successfully!")
            self.load_settings()  # refresh so password/PIN fields reset to blank
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ── DATABASE ACTIONS ──────────────────────────────────────────────────────

    def _backup_db(self):
        try:
            path = self.service.backup_database()
            QMessageBox.information(
                self, "Backup Complete",
                f"✅ Database backed up to:\n{path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", str(e))

    def _restore_db(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Backup File", "backups", "Database Files (*.db)"
        )
        if not path:
            return
        confirm = QMessageBox.question(
            self, "Confirm Restore",
            "⚠️  This will REPLACE your current database!\n"
            "All unsaved data will be lost.\n\nContinue?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.service.restore_database(path)
                QMessageBox.information(
                    self, "Restored",
                    "✅ Database restored.\nPlease restart the app now."
                )
            except Exception as e:
                QMessageBox.critical(self, "Restore Failed", str(e))

    def _export_excel(self):
        try:
            path = self.service.export_all_to_excel()
            reply = QMessageBox.information(
                self, "Export Complete",
                f"✅ Exported to:\n{path}\n\nOpen the file now?",
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                webbrowser.open(f"file:///{os.path.abspath(path)}")
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", str(e))

    def _open_folder(self, folder: str):
        os.makedirs(folder, exist_ok=True)
        webbrowser.open(f"file:///{os.path.abspath(folder)}")