from sqlalchemy import or_
from database.connection import SessionLocal
from app.suppliers.supplier_model import Supplier


class SupplierService:

    def add_supplier(
        self,
        supplier_name: str,
        mobile: str = "",
        gst_number: str = "",
        email: str = "",
        address: str = "",
        opening_balance: float = 0.0,
        alternate_mobile: str = "",
        city: str = "",
        pincode: str = "",
        notes: str = "",
    ) -> int:
        with SessionLocal() as session:
            supplier = Supplier(
                supplier_name    = supplier_name.strip(),
                mobile           = mobile.strip(),
                alternate_mobile = alternate_mobile.strip(),
                gst_number       = gst_number.strip(),
                email            = email.strip(),
                address          = address.strip(),
                city             = city.strip(),
                pincode          = pincode.strip(),
                opening_balance  = opening_balance,
                notes            = notes.strip(),
            )
            session.add(supplier)
            session.commit()
            session.refresh(supplier)
            return supplier.supplier_id

    def get_all_suppliers(self) -> list:
        with SessionLocal() as session:
            suppliers = (
                session.query(Supplier)
                .order_by(Supplier.supplier_name.asc())
                .all()
            )
            session.expunge_all()
            return suppliers

    def get_supplier_by_id(self, supplier_id: int):
        with SessionLocal() as session:
            supplier = session.get(Supplier, supplier_id)
            if supplier:
                session.expunge(supplier)
            return supplier

    def search_suppliers(self, keyword: str) -> list:
        kw = f"%{keyword}%"
        with SessionLocal() as session:
            suppliers = (
                session.query(Supplier)
                .filter(
                    or_(
                        Supplier.supplier_name.ilike(kw),
                        Supplier.mobile.ilike(kw),
                        Supplier.gst_number.ilike(kw),
                        Supplier.email.ilike(kw),
                        Supplier.city.ilike(kw),
                    )
                )
                .order_by(Supplier.supplier_name.asc())
                .all()
            )
            session.expunge_all()
            return suppliers

    def update_supplier(
        self,
        supplier_id: int,
        supplier_name: str,
        mobile: str = "",
        gst_number: str = "",
        email: str = "",
        address: str = "",
        opening_balance: float = 0.0,
        alternate_mobile: str = "",
        city: str = "",
        pincode: str = "",
        notes: str = "",
    ) -> bool:
        with SessionLocal() as session:
            supplier = session.get(Supplier, supplier_id)
            if not supplier:
                return False
            supplier.supplier_name    = supplier_name.strip()
            supplier.mobile           = mobile.strip()
            supplier.alternate_mobile = alternate_mobile.strip()
            supplier.gst_number       = gst_number.strip()
            supplier.email            = email.strip()
            supplier.address          = address.strip()
            supplier.city             = city.strip()
            supplier.pincode          = pincode.strip()
            supplier.opening_balance  = opening_balance
            supplier.notes            = notes.strip()
            session.commit()
            return True

    def delete_supplier(self, supplier_id: int) -> bool:
        with SessionLocal() as session:
            supplier = session.get(Supplier, supplier_id)
            if not supplier:
                return False
            session.delete(supplier)
            session.commit()
            return True

    def get_total_count(self) -> int:
        with SessionLocal() as session:
            return session.query(Supplier).count()