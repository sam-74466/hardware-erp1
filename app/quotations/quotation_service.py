from sqlalchemy import or_, func
from database.connection import SessionLocal
from app.quotations.quotation_model import Quotation


class QuotationService:

    def generate_quotation_no(self) -> str:
        with SessionLocal() as session:
            last = (
                session.query(Quotation)
                .order_by(Quotation.quotation_id.desc())
                .first()
            )
            if not last:
                return "QT-0001"
            try:
                last_no = int(last.quotation_no.split("-")[1])
            except Exception:
                last_no = 0
            return f"QT-{last_no + 1:04d}"

    def add_quotation(
        self,
        customer_name: str,
        mobile: str,
        product_name: str,
        quantity: int,
        rate: float,
        gst_percent: float,
        email: str = "",
        address: str = "",
        notes: str = "",
    ) -> str:
        with SessionLocal() as session:
            subtotal   = round(quantity * rate, 2)
            gst_amount = round(subtotal * gst_percent / 100, 2)
            total      = round(subtotal + gst_amount, 2)

            quotation = Quotation(
                quotation_no  = self.generate_quotation_no(),
                customer_name = customer_name.strip(),
                mobile        = mobile.strip(),
                email         = email.strip(),
                address       = address.strip(),
                product_name  = product_name.strip(),
                quantity      = quantity,
                rate          = rate,
                gst_percent   = gst_percent,
                subtotal      = subtotal,
                gst_amount    = gst_amount,
                total_amount  = total,
                notes         = notes.strip(),
                status        = "Draft",
            )
            session.add(quotation)
            session.commit()
            session.refresh(quotation)
            return quotation.quotation_no

    def get_all_quotations(self) -> list:
        with SessionLocal() as session:
            items = (
                session.query(Quotation)
                .order_by(Quotation.quotation_id.desc())
                .all()
            )
            session.expunge_all()
            return items

    def get_quotation_by_no(self, quotation_no: str):
        with SessionLocal() as session:
            q = (
                session.query(Quotation)
                .filter(Quotation.quotation_no == quotation_no)
                .first()
            )
            if q:
                session.expunge(q)
            return q

    def search_quotations(self, keyword: str) -> list:
        kw = f"%{keyword}%"
        with SessionLocal() as session:
            items = (
                session.query(Quotation)
                .filter(
                    or_(
                        Quotation.customer_name.ilike(kw),
                        Quotation.quotation_no.ilike(kw),
                        Quotation.product_name.ilike(kw),
                        Quotation.mobile.ilike(kw),
                    )
                )
                .order_by(Quotation.quotation_id.desc())
                .all()
            )
            session.expunge_all()
            return items

    def delete_quotation(self, quotation_no: str) -> bool:
        with SessionLocal() as session:
            q = (
                session.query(Quotation)
                .filter(Quotation.quotation_no == quotation_no)
                .first()
            )
            if not q:
                return False
            session.delete(q)
            session.commit()
            return True

    def convert_to_sale(self, quotation_no: str):
        from app.sales.sale_service import SaleService
        with SessionLocal() as session:
            q = (
                session.query(Quotation)
                .filter(Quotation.quotation_no == quotation_no)
                .first()
            )
            if not q:
                raise ValueError("Quotation not found")
            if q.status == "Converted":
                raise ValueError("Already converted to sale")

            SaleService().add_sale(
                customer_name = q.customer_name,
                product_name  = q.product_name,
                quantity      = q.quantity,
            )
            q.status = "Converted"
            session.commit()

    def get_total_count(self) -> int:
        with SessionLocal() as session:
            return session.query(func.count(Quotation.quotation_id)).scalar() or 0