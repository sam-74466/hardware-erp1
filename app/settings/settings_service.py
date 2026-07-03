# app/settings/settings_service.py
import os
import shutil
import bcrypt
from datetime import datetime
from database.connection import SessionLocal
from app.settings.settings_model import Setting


class SettingsService:

    # ── Password helpers ──────────────────────────────────────────────────────
    @staticmethod
    def hash_value(plain: str) -> str:
        return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def _check_value(plain: str, stored: str) -> bool:
        if not stored:
            return False
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), stored.encode("utf-8"))
        except (ValueError, TypeError):
            return stored == plain

    @staticmethod
    def _is_hashed(value: str) -> bool:
        return bool(value) and (value.startswith("$2b$") or value.startswith("$2a$"))

    # ── Bootstrap ─────────────────────────────────────────────────────────────
    def create_default_admin(self):
        with SessionLocal() as session:
            if not session.query(Setting).first():
                s = Setting()
                s.admin_password = self.hash_value(s.admin_password or "admin123")
                session.add(s)
                session.commit()

    # ── Read ──────────────────────────────────────────────────────────────────
    def get_settings(self) -> Setting | None:
        with SessionLocal() as session:
            s = session.query(Setting).first()
            if s:
                session.expunge(s)
            return s

    def get_admin(self) -> Setting | None:
        return self.get_settings()

    def has_admin(self) -> bool:
        with SessionLocal() as session:
            return session.query(Setting).count() > 0

    # ── Update all ────────────────────────────────────────────────────────────
    def update_settings(self, **kwargs) -> bool:
        if kwargs.get("admin_password"):
            kwargs["admin_password"] = self.hash_value(kwargs["admin_password"])
        else:
            kwargs.pop("admin_password", None)

        if kwargs.get("app_pin"):
            kwargs["app_pin"] = self.hash_value(kwargs["app_pin"])
        else:
            kwargs.pop("app_pin", None)

        with SessionLocal() as session:
            setting = session.query(Setting).first()
            if not setting:
                setting = Setting()
                session.add(setting)
            for key, value in kwargs.items():
                if hasattr(setting, key):
                    setattr(setting, key, value)
            session.commit()
            return True

    # ── Validate login ────────────────────────────────────────────────────────
    def validate_login(self, admin_id: str, password: str) -> bool:
        s = self.get_settings()
        if not s:
            return False
        if s.admin_id != admin_id:
            return False
        ok = self._check_value(password, s.admin_password)
        if ok and not self._is_hashed(s.admin_password):
            self.update_settings(admin_password=password)
        return ok

    def validate_pin(self, pin: str) -> bool:
        s = self.get_settings()
        if not s or not s.app_pin:
            return False
        ok = self._check_value(pin, s.app_pin)
        if ok and not self._is_hashed(s.app_pin):
            self.update_settings(app_pin=pin)
        return ok

    # ── DB Backup ─────────────────────────────────────────────────────────────
    def backup_database(self, db_path: str = "erp.db") -> str:
        os.makedirs("backups", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = os.path.join("backups", f"backup_{timestamp}.db")
        if os.path.exists(db_path):
            shutil.copy2(db_path, dest)
            return dest
        raise FileNotFoundError(f"Database file not found: {db_path}")

    def restore_database(self, backup_path: str, db_path: str = "erp.db") -> bool:
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Backup not found: {backup_path}")
        shutil.copy2(backup_path, db_path)
        return True

    # ── Export to Excel ───────────────────────────────────────────────────────
    def export_all_to_excel(self) -> str:
        import openpyxl
        from app.products.product_model  import Product
        from app.customers.customer_model import Customer
        from app.sales.sale_model         import Sale
        from app.suppliers.supplier_model import Supplier

        os.makedirs("exports", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath  = os.path.join("exports", f"ERP_Export_{timestamp}.xlsx")

        wb = openpyxl.Workbook()

        with SessionLocal() as session:
            ws = wb.active
            ws.title = "Products"
            ws.append(["ID", "Name", "Category", "Brand", "Unit", "HSN", "GST%",
                        "Purchase ₹", "Selling ₹", "Stock"])
            for p in session.query(Product).all():
                ws.append([p.product_id, p.product_name, p.category, p.brand,
                            p.unit, p.hsn_code, float(p.gst_percent or 0),
                            float(p.purchase_price or 0), float(p.selling_price or 0),
                            p.stock_quantity])

            ws2 = wb.create_sheet("Customers")
            ws2.append(["ID", "Name", "Mobile", "Email", "City", "GST"])
            for c in session.query(Customer).all():
                ws2.append([c.customer_id, c.name, c.mobile, c.email,
                             getattr(c, "city", ""), c.gst_number])

            ws3 = wb.create_sheet("Sales")
            ws3.append(["Invoice No", "Customer", "Total ₹", "Payment Mode", "Date"])
            for s in session.query(Sale).all():
                ws3.append([s.invoice_no, s.customer_name,
                             float(s.total_amount or 0),
                             s.payment_mode,
                             s.sale_date.strftime("%d-%m-%Y") if s.sale_date else ""])

            ws4 = wb.create_sheet("Suppliers")
            ws4.append(["ID", "Name", "Mobile", "GST", "City"])
            for s in session.query(Supplier).all():
                ws4.append([s.supplier_id, s.supplier_name, s.mobile,
                             s.gst_number, getattr(s, "city", "")])

        wb.save(filepath)
        return filepath