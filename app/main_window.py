from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QMessageBox, QGroupBox, QFrame,
    QScrollArea, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QTimer, QDateTime
from PySide6.QtGui import QFont, QColor
from PySide6.QtGui import QIcon

# ─────────────────────────────────────────────
#  THEME  (Steel Blue + Dark Slate — Hardware feel)
# ─────────────────────────────────────────────
PRIMARY       = "#2563EB"   # steel blue — action
PRIMARY_DIM   = "#1D4ED8"
SURFACE       = "#0F172A"   # deep navy background
SURFACE_MID   = "#1E293B"   # card / panel background
SURFACE_LIGHT = "#334155"   # border / hover
TEXT_MAIN     = "#F1F5F9"
TEXT_SUB      = "#94A3B8"
TEXT_ACCENT   = "#38BDF8"   # sky blue accent for values
SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"
PURPLE        = "#A78BFA"

STYLESHEET = f"""
QWidget {{
    background-color: {SURFACE};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}

/* ── Sidebar ── */
QWidget#sidebar {{
    background-color: {SURFACE_MID};
    border-right: 1px solid {SURFACE_LIGHT};
}}

QLabel#brand_name {{
    font-size: 15px;
    font-weight: bold;
    color: {TEXT_MAIN};
    padding: 0px;
}}

QLabel#brand_sub {{
    font-size: 10px;
    color: {TEXT_SUB};
    letter-spacing: 2px;
}}

QLabel#nav_section {{
    font-size: 9px;
    font-weight: bold;
    color: {TEXT_SUB};
    letter-spacing: 2px;
    padding: 14px 0px 4px 4px;
}}

QPushButton#nav_btn {{
    background-color: transparent;
    color: {TEXT_SUB};
    border: none;
    border-radius: 6px;
    padding: 9px 12px;
    text-align: left;
    font-size: 13px;
}}

QPushButton#nav_btn:hover {{
    background-color: {SURFACE_LIGHT};
    color: {TEXT_MAIN};
}}

QPushButton#nav_btn:pressed {{
    background-color: {PRIMARY};
    color: white;
}}

/* ── Header ── */
QWidget#topbar {{
    background-color: {SURFACE_MID};
    border-bottom: 1px solid {SURFACE_LIGHT};
}}

QLabel#page_title {{
    font-size: 18px;
    font-weight: bold;
    color: {TEXT_MAIN};
}}

QLabel#clock_label {{
    font-size: 12px;
    color: {TEXT_SUB};
}}

/* ── Stat Cards ── */
QFrame#stat_frame {{
    background-color: {SURFACE_MID};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 10px;
}}

QLabel#stat_value {{
    font-size: 24px;
    font-weight: bold;
    color: {TEXT_ACCENT};
}}

QLabel#stat_key {{
    font-size: 11px;
    color: {TEXT_SUB};
    letter-spacing: 1px;
}}

QLabel#stat_icon {{
    font-size: 22px;
}}

/* ── Module Section Headers ── */
QLabel#section_header {{
    font-size: 11px;
    font-weight: bold;
    color: {TEXT_SUB};
    letter-spacing: 2px;
    padding-top: 6px;
}}

/* ── Module Buttons (main grid) ── */
QPushButton#module_btn {{
    background-color: {SURFACE_MID};
    color: {TEXT_MAIN};
    border: 1px solid {SURFACE_LIGHT};
    border-radius: 8px;
    padding: 14px 12px;
    text-align: left;
    font-size: 13px;
}}

QPushButton#module_btn:hover {{
    background-color: {SURFACE_LIGHT};
    border-color: {PRIMARY};
    color: {TEXT_ACCENT};
}}

QPushButton#module_btn:pressed {{
    background-color: {PRIMARY_DIM};
    color: white;
}}

/* ── Scroll Area ── */
QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollBar:vertical {{
    background: {SURFACE};
    width: 6px;
    border-radius: 3px;
}}

QScrollBar::handle:vertical {{
    background: {SURFACE_LIGHT};
    border-radius: 3px;
    min-height: 20px;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* ── Divider ── */
QFrame#divider {{
    background-color: {SURFACE_LIGHT};
    max-height: 1px;
}}
"""


def try_import(module_path: str, class_name: str):
    try:
        import importlib
        mod = importlib.import_module(module_path)
        return getattr(mod, class_name, None)
    except Exception:
        return None


# ─────────────────────────────────────────────
#  WINDOW REGISTRY
# ─────────────────────────────────────────────
WINDOW_REGISTRY = {
    "products":         ("app.products.product_window",           "ProductWindow"),
    "customers":        ("app.customers.customer_window",         "CustomerWindow"),
    "suppliers":        ("app.suppliers.supplier_window",         "SupplierWindow"),
    "sales":            ("app.sales.sale_window",                 "SaleWindow"),
    "purchases":        ("app.purchases.purchase_window",         "PurchaseWindow"),
    "inventory":        ("app.inventory.inventory_window",        "InventoryWindow"),
    "payments":         ("app.payments.payment_window",           "PaymentWindow"),
    "expenses":         ("app.expenses.expense_window",           "ExpenseWindow"),
    "cashbook":         ("app.cashbook.cashbook_window",          "CashBookWindow"),
    "bankbook":         ("app.bankbook.bankbook_window",          "BankBookWindow"),
    "quotations":       ("app.quotations.quotation_window",       "QuotationWindow"),
    "purchase_orders":  ("app.purchase_orders.po_window",         "PurchaseOrderWindow"),
    "customer_ledger":  ("app.ledgers.customer_ledger_window",    "CustomerLedgerWindow"),
    "supplier_ledger":  ("app.ledgers.supplier_ledger_window",    "SupplierLedgerWindow"),
    "purchase_history": ("app.history.purchase_history_window",   "PurchaseHistoryWindow"),
    "reports":          ("app.reports.report_window",             "ReportWindow"),
    "fast_moving":      ("app.reports.fast_moving_window",        "FastMovingWindow"),
    "profit_loss":      ("app.profit_loss.profit_loss_window",    "ProfitLossWindow"),
    "loyalty":          ("app.loyalty.loyalty_window",            "LoyaltyWindow"),
    "activity":         ("app.activity_logs.log_window",          "ActivityLogWindow"),
    "settings":         ("app.settings.settings_window",          "SettingsWindow"),
    "users":            ("app.users.user_management_window",      "UserManagementWindow"),
}

# ─────────────────────────────────────────────
#  SIDEBAR NAV  (quick-access vertical nav)
# ─────────────────────────────────────────────
SIDEBAR_NAV = [
    ("QUICK ACCESS", [
        ("🧾", "Sales / Billing",   "sales"),
        ("🛒", "Purchases",         "purchases"),
        ("📦", "Products",          "products"),
        ("📊", "Inventory",         "inventory"),
    ]),
    ("FINANCE", [
        ("💰", "Payments",          "payments"),
        ("📒", "Cash Book",         "cashbook"),
        ("🏦", "Bank Book",         "bankbook"),
    ]),
    ("REPORTS", [
        ("📈", "Reports",           "reports"),
        ("📊", "Profit & Loss",     "profit_loss"),
        ("🚀", "Fast Moving",       "fast_moving"),
    ]),
    ("SYSTEM", [
        ("⚙",  "Settings",          "settings"),
        ("📋", "Activity Logs",     "activity"),
        ("👥", "User Management",   "users"),
    ]),
]

# ─────────────────────────────────────────────
#  MAIN GRID GROUPS  (content area)
# ─────────────────────────────────────────────
BUTTON_GROUPS = [
    ("📁  MASTERS", 3, [
        ("products",        "📦", "Products"),
        ("customers",       "👥", "Customers"),
        ("suppliers",       "🏭", "Suppliers"),
    ]),
    ("🔄  TRANSACTIONS", 3, [
        ("sales",           "🧾", "Sales / Billing"),
        ("purchases",       "🛒", "Purchases"),
        ("inventory",       "📊", "Inventory"),
    ]),
    ("💳  FINANCE", 4, [
        ("payments",        "💰", "Payments"),
        ("expenses",        "💸", "Expenses"),
        ("cashbook",        "📒", "Cash Book"),
        ("bankbook",        "🏦", "Bank Book"),
    ]),
    ("📄  ORDERS & DOCUMENTS", 2, [
        ("quotations",      "📄", "Quotations"),
        ("purchase_orders", "📑", "Purchase Orders"),
    ]),
    ("📚  LEDGERS & HISTORY", 3, [
        ("customer_ledger",  "📗", "Customer Ledger"),
        ("supplier_ledger",  "📘", "Supplier Ledger"),
        ("purchase_history", "🕓", "Purchase History"),
    ]),
    ("📈  ANALYTICS & REPORTS", 3, [
        ("reports",         "📈", "Reports"),
        ("fast_moving",     "🚀", "Fast Moving Items"),
        ("profit_loss",     "📊", "Profit & Loss"),
    ]),
    ("⚙  SYSTEM", 4, [
        ("loyalty",         "🎁", "Loyalty Points"),
        ("activity",        "📋", "Activity Logs"),
        ("users",           "👥", "User Management"),
        ("settings",        "⚙",  "Settings"),
    ]),
]


# ─────────────────────────────────────────────
#  STAT CARD WIDGET
# ─────────────────────────────────────────────
class StatCard(QWidget):

    def __init__(self, icon: str, label: str, value: str = "—", accent: str = TEXT_ACCENT):
        super().__init__()

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        frame = QFrame()
        frame.setObjectName("stat_frame")
        frame.setMinimumHeight(90)

        inner = QHBoxLayout(frame)
        inner.setContentsMargins(16, 14, 16, 14)
        inner.setSpacing(14)

        # Icon column
        icon_label = QLabel(icon)
        icon_label.setObjectName("stat_icon")
        icon_label.setFixedWidth(36)
        icon_label.setAlignment(Qt.AlignCenter)

        # Text column
        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("stat_value")
        self.value_label.setStyleSheet(f"color: {accent}; font-size: 22px; font-weight: bold;")

        key_label = QLabel(label.upper())
        key_label.setObjectName("stat_key")

        text_col.addWidget(self.value_label)
        text_col.addWidget(key_label)

        inner.addWidget(icon_label)
        inner.addLayout(text_col)
        inner.addStretch()

        outer.addWidget(frame)

    def set_value(self, value: str):
        self.value_label.setText(value)


# ─────────────────────────────────────────────
#  DIVIDER
# ─────────────────────────────────────────────
def make_divider() -> QFrame:
    line = QFrame()
    line.setObjectName("divider")
    line.setFrameShape(QFrame.HLine)
    return line


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class MainWindow(QWidget):

    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Pawar Hardware ERP")
        self.setWindowIcon(QIcon("assets/app_icon.ico"))
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(STYLESHEET)
        self._open_windows = {}

        # ── Root: sidebar + main area ──────────────────────────
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())
        root.addLayout(self._build_main_area(), stretch=1)

        self.load_stats()

        # ── Clock timer ────────────────────────────────────────
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_clock)
        self._timer.start(1000)
        self._update_clock()

    # ── SIDEBAR ───────────────────────────────────────────────
    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(2)

        # Brand block
        brand_row = QHBoxLayout()
        logo = QLabel("🔩")
        logo.setFixedSize(36, 36)
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet(f"""
            background-color: {PRIMARY};
            border-radius: 8px;
            font-size: 18px;
        """)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        brand_name = QLabel("Pawar Hardware")
        brand_name.setObjectName("brand_name")
        brand_sub = QLabel("ERP SYSTEM")
        brand_sub.setObjectName("brand_sub")
        brand_text.addWidget(brand_name)
        brand_text.addWidget(brand_sub)

        brand_row.addWidget(logo)
        brand_row.addLayout(brand_text)
        brand_row.addStretch()
        layout.addLayout(brand_row)
        layout.addSpacing(10)
        layout.addWidget(make_divider())

        # Nav groups
        for section_title, items in SIDEBAR_NAV:
            section_lbl = QLabel(section_title)
            section_lbl.setObjectName("nav_section")
            layout.addWidget(section_lbl)

            for icon, label, key in items:
                btn = QPushButton(f"  {icon}  {label}")
                btn.setObjectName("nav_btn")
                btn.setMinimumHeight(36)
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked=False, k=key: self._open(k))
                layout.addWidget(btn)

        layout.addStretch()

        # ── Logged-in user info ───────────────────────────────────────────────
        if self.current_user:
            role_icon = "🔑" if self.current_user.is_admin else "👤"
            user_lbl = QLabel(
                f"{role_icon}  {self.current_user.full_name or self.current_user.username}\n"
                f"    {'Administrator' if self.current_user.is_admin else 'User'}"
            )
            user_lbl.setStyleSheet(
                f"color: {TEXT_SUB}; font-size: 11px; "
                f"padding: 8px 4px 4px 4px; border-top: 1px solid {SURFACE_LIGHT};"
            )
            layout.addWidget(user_lbl)

        ver = QLabel("v2.0  •  Pawar Hardware")
        ver.setStyleSheet(f"font-size: 10px; color: {TEXT_SUB};")
        ver.setAlignment(Qt.AlignCenter)
        layout.addWidget(ver)

        return sidebar

    # ── MAIN AREA ─────────────────────────────────────────────
    def _build_main_area(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)

        col.addWidget(self._build_topbar())

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 20, 24, 24)
        content_layout.setSpacing(16)

        # Stat cards row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.stat_products  = StatCard("📦", "Products",      accent=TEXT_ACCENT)
        self.stat_customers = StatCard("👥", "Customers",     accent=SUCCESS)
        self.stat_sales     = StatCard("🧾", "Today's Sales", accent=WARNING)
        self.stat_lowstock  = StatCard("⚠️", "Low Stock",     accent=DANGER)
        for card in (self.stat_products, self.stat_customers,
                     self.stat_sales, self.stat_lowstock):
            stats_row.addWidget(card)
        content_layout.addLayout(stats_row)

        content_layout.addWidget(make_divider())

        # Module button groups
        for group_title, cols, entries in BUTTON_GROUPS:
            sec_lbl = QLabel(group_title)
            sec_lbl.setObjectName("section_header")
            content_layout.addWidget(sec_lbl)

            grid = QGridLayout()
            grid.setSpacing(8)
            for i, (key, icon, label) in enumerate(entries):
                btn = QPushButton(f"  {icon}   {label}")
                btn.setObjectName("module_btn")
                btn.setMinimumHeight(48)
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked=False, k=key: self._open(k))
                row, col_idx = divmod(i, cols)
                grid.addWidget(btn, row, col_idx)

            total = len(entries)
            remainder = total % cols
            if remainder:
                for fill in range(cols - remainder):
                    spacer_btn = QWidget()
                    spacer_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                    spacer_btn.setFixedHeight(48)
                    grid.addWidget(spacer_btn, total // cols, remainder + fill)

            content_layout.addLayout(grid)

        content_layout.addStretch()
        scroll.setWidget(content)
        col.addWidget(scroll)
        return col

    # ── TOP BAR ───────────────────────────────────────────────
    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("topbar")
        bar.setFixedHeight(54)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 0, 24, 0)

        self.page_title = QLabel("Dashboard")
        self.page_title.setObjectName("page_title")

        layout.addWidget(self.page_title)
        layout.addStretch()

        self.clock_label = QLabel()
        self.clock_label.setObjectName("clock_label")
        layout.addWidget(self.clock_label)

        return bar

    # ── CLOCK ────────────────────────────────────────────────
    def _update_clock(self):
        now = QDateTime.currentDateTime()
        self.clock_label.setText(now.toString("ddd, dd MMM yyyy   hh:mm:ss"))

    # ── WINDOW OPENER ────────────────────────────────────────
    def _open(self, key: str):

        # Admin-only modules
        ADMIN_ONLY = {
            "suppliers", "reports", "fast_moving", "profit_loss",
            "activity", "settings", "purchase_orders", "users",
            "supplier_ledger", "purchase_history", "expenses",
            "bankbook", "cashbook",
        }

        if key in ADMIN_ONLY:
            if not self.current_user or not self.current_user.is_admin:
                QMessageBox.warning(
                    self, "Access Denied",
                    "⛔  This section requires Admin access.\n"
                    "Please contact your administrator."
                )
                return

        # pass current_user to windows that need it
        USER_AWARE = {"users", "settings"}

        if key in self._open_windows:
            win = self._open_windows[key]
            if win.isVisible():
                win.raise_()
                win.activateWindow()
                return
            else:
                del self._open_windows[key]

        module_path, class_name = WINDOW_REGISTRY.get(key, (None, None))
        if not module_path:
            QMessageBox.warning(self, "Not Configured",
                f"No window registered for key: '{key}'")
            return

        WindowClass = try_import(module_path, class_name)
        if WindowClass is None:
            QMessageBox.warning(self, "Module Not Found",
                f"Could not load:\n\n"
                f"  File  : {module_path.replace('.', '/')}.py\n"
                f"  Class : {class_name}\n\n"
                f"Make sure the file exists and the class name matches exactly.")
            return

        try:
            if key in USER_AWARE:
                win = WindowClass(current_user=self.current_user)
            else:
                win = WindowClass()
            win.show()
            self._open_windows[key] = win
        except Exception as e:
            QMessageBox.critical(self, "Error Opening Window", str(e))

    # ── STATS LOADER ─────────────────────────────────────────
    def load_stats(self):
        try:
            from database.connection import SessionLocal
            from app.products.product_model import Product
            from app.customers.customer_model import Customer

            db = SessionLocal()

            try:
                total_products = db.query(Product).count()
                self.stat_products.set_value(str(total_products))

                total_customers = db.query(Customer).count()
                self.stat_customers.set_value(str(total_customers))

                low_stock = (
                    db.query(Product)
                    .filter(
                        Product.stock_quantity <= Product.min_stock_alert
                    )
                    .count()
                )
                self.stat_lowstock.set_value(str(low_stock))

                self.stat_sales.set_value("₹0")

            finally:
                db.close()

        except Exception as e:
            print("Dashboard Stats Error:", e)
            self.stat_products.set_value("0")
            self.stat_customers.set_value("0")
            self.stat_lowstock.set_value("0")
            self.stat_sales.set_value("₹0")