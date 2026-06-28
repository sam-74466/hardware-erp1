from contextlib import contextmanager
from datetime import datetime

from database.connection import SessionLocal
from app.customers.customer_model import Customer


@contextmanager
def _session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


class CustomerService:

    # ─────────────────────────────────────────────────────
    # CREATE
    # ─────────────────────────────────────────────────────
    def add_customer(
        self,
        name: str,
        customer_type: str = "Retail",
        mobile: str = "",
        whatsapp: str = "",
        alternate_mobile: str = "",
        email: str = "",
        gst_number: str = "",
        address: str = "",
        city: str = "",
        pincode: str = "",
        credit_limit: float = 0.0,
        outstanding_balance: float = 0.0,
        is_active: bool = True,
        notes: str = "",
    ) -> Customer:

        if not name.strip():
            raise ValueError("Customer name is required.")

        with _session() as db:
            customer = Customer(
                name                = name.strip(),
                customer_type       = customer_type,
                mobile              = mobile.strip() or None,
                whatsapp            = whatsapp.strip() or None,
                alternate_mobile    = alternate_mobile.strip() or None,
                email               = email.strip() or None,
                gst_number          = gst_number.strip() or None,
                address             = address.strip() or None,
                city                = city.strip() or None,
                pincode             = pincode.strip() or None,
                credit_limit        = credit_limit,
                outstanding_balance = outstanding_balance,
                is_active           = is_active,
                notes               = notes.strip() or None,
            )
            db.add(customer)
            db.flush()
            db.refresh(customer)
            db.expunge(customer)
            return customer

    # ─────────────────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────────────────
    def get_all_customers(self, active_only: bool = False) -> list[Customer]:
        with _session() as db:
            q = db.query(Customer)
            if active_only:
                q = q.filter(Customer.is_active == True)
            customers = q.order_by(Customer.name.asc()).all()
            db.expunge_all()
            return customers

    def get_customer_by_id(self, customer_id: int):
        with _session() as db:
            customer = db.get(Customer, customer_id)
            if customer:
                db.expunge(customer)
            return customer

    def search_customers(self, keyword: str, active_only: bool = False) -> list[Customer]:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            q = (
                db.query(Customer)
                .filter(
                    Customer.name.ilike(kw)
                    | Customer.mobile.ilike(kw)
                    | Customer.whatsapp.ilike(kw)
                    | Customer.city.ilike(kw)
                    | Customer.gst_number.ilike(kw)
                    | Customer.customer_type.ilike(kw)
                )
            )
            if active_only:
                q = q.filter(Customer.is_active == True)
            customers = q.order_by(Customer.name.asc()).all()
            db.expunge_all()
            return customers

    # ─────────────────────────────────────────────────────
    # UPDATE
    # ─────────────────────────────────────────────────────
    def update_customer(
        self,
        customer_id: int,
        name: str,
        customer_type: str = "Retail",
        mobile: str = "",
        whatsapp: str = "",
        alternate_mobile: str = "",
        email: str = "",
        gst_number: str = "",
        address: str = "",
        city: str = "",
        pincode: str = "",
        credit_limit: float = 0.0,
        outstanding_balance: float = 0.0,
        is_active: bool = True,
        notes: str = "",
    ):
        if not name.strip():
            raise ValueError("Customer name is required.")

        with _session() as db:
            customer = db.get(Customer, customer_id)
            if not customer:
                raise LookupError(f"Customer ID {customer_id} not found.")

            customer.name                = name.strip()
            customer.customer_type       = customer_type
            customer.mobile              = mobile.strip() or None
            customer.whatsapp            = whatsapp.strip() or None
            customer.alternate_mobile    = alternate_mobile.strip() or None
            customer.email               = email.strip() or None
            customer.gst_number          = gst_number.strip() or None
            customer.address             = address.strip() or None
            customer.city                = city.strip() or None
            customer.pincode             = pincode.strip() or None
            customer.credit_limit        = credit_limit
            customer.outstanding_balance = outstanding_balance
            customer.is_active           = is_active
            customer.notes               = notes.strip() or None
            customer.updated_at          = datetime.now()

            db.flush()
            db.refresh(customer)
            db.expunge(customer)
            return customer

    # ─────────────────────────────────────────────────────
    # DELETE
    # ─────────────────────────────────────────────────────
    def delete_customer(self, customer_id: int):
        with _session() as db:
            customer = db.get(Customer, customer_id)
            if not customer:
                raise LookupError(f"Customer ID {customer_id} not found.")
            db.delete(customer)

    # ─────────────────────────────────────────────────────
    # EXPORT
    # ─────────────────────────────────────────────────────
    def get_customers_as_dicts(self, active_only: bool = False) -> list[dict]:
        customers = self.get_all_customers(active_only=active_only)
        return [
            {
                "ID":                   c.customer_id,
                "Name":                 c.name,
                "Type":                 c.customer_type,
                "Mobile":               c.mobile or "",
                "WhatsApp":             c.whatsapp or "",
                "Alt. Mobile":          c.alternate_mobile or "",
                "Email":                c.email or "",
                "GST Number":           c.gst_number or "",
                "Address":              c.address or "",
                "City":                 c.city or "",
                "Pincode":              c.pincode or "",
                "Credit Limit":         float(c.credit_limit or 0),
                "Outstanding Balance":  float(c.outstanding_balance or 0),
                "Active":               "Yes" if c.is_active else "No",
                "Notes":                c.notes or "",
                "Created At":           c.created_at.strftime("%d-%m-%Y") if c.created_at else "",
            }
            for c in customers
        ]