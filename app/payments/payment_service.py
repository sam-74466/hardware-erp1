from sqlalchemy import func, or_
from database.connection import SessionLocal
from app.payments.payment_model import Payment


class PaymentService:

    # ── Payment Number ────────────────────────────────────────────────────────
    def generate_payment_no(self) -> str:
        with SessionLocal() as session:
            count = session.query(func.count(Payment.payment_id)).scalar() or 0
            return f"PAY-{count + 1:04d}"

    # ── Create ────────────────────────────────────────────────────────────────
    def add_payment(
        self,
        party_type: str,
        party_name: str,
        reference_type: str,
        reference_no: str,
        payment_mode: str,
        total_amount: float,
        paid_amount: float,
        remarks: str = "",
    ) -> str:
        if not party_name or not party_name.strip():
            raise ValueError("Party name is required")
        if total_amount < 0:
            raise ValueError("Total amount cannot be negative")
        if paid_amount < 0:
            raise ValueError("Paid amount cannot be negative")

        with SessionLocal() as session:
            balance = round(float(total_amount) - float(paid_amount), 2)
            payment = Payment(
                payment_no     = self.generate_payment_no(),
                party_type     = party_type,
                party_name     = party_name.strip(),
                reference_type = reference_type,
                reference_no   = reference_no.strip(),
                payment_mode   = payment_mode,
                total_amount   = round(float(total_amount), 2),
                paid_amount    = round(float(paid_amount), 2),
                balance_amount = balance,
                remarks        = remarks.strip(),
            )
            session.add(payment)
            session.commit()
            session.refresh(payment)
            return payment.payment_no

    # ── Read ──────────────────────────────────────────────────────────────────
    def get_all_payments(self) -> list:
        with SessionLocal() as session:
            payments = (
                session.query(Payment)
                .order_by(Payment.payment_id.desc())
                .all()
            )
            session.expunge_all()
            return payments

    def get_payment_by_id(self, payment_id: int):
        with SessionLocal() as session:
            payment = session.get(Payment, payment_id)
            if payment:
                session.expunge(payment)
            return payment

    def search_payments(self, keyword: str) -> list:
        kw = f"%{keyword}%"
        with SessionLocal() as session:
            payments = (
                session.query(Payment)
                .filter(
                    or_(
                        Payment.party_name.ilike(kw),
                        Payment.payment_no.ilike(kw),
                        Payment.reference_no.ilike(kw),
                    )
                )
                .order_by(Payment.payment_id.desc())
                .all()
            )
            session.expunge_all()
            return payments

    def get_payments_by_party(self, party_name: str) -> list:
        with SessionLocal() as session:
            payments = (
                session.query(Payment)
                .filter(Payment.party_name.ilike(f"%{party_name}%"))
                .order_by(Payment.payment_date.desc())
                .all()
            )
            session.expunge_all()
            return payments

    def get_customer_payments(self, customer_name: str) -> list:
        with SessionLocal() as session:
            payments = (
                session.query(Payment)
                .filter(
                    Payment.party_type == "Customer",
                    Payment.party_name.ilike(f"%{customer_name}%"),
                )
                .order_by(Payment.payment_date.desc())
                .all()
            )
            session.expunge_all()
            return payments

    # ── Update ────────────────────────────────────────────────────────────────
    def update_payment(
        self,
        payment_id: int,
        party_type: str,
        party_name: str,
        reference_type: str,
        reference_no: str,
        payment_mode: str,
        total_amount: float,
        paid_amount: float,
        remarks: str = "",
    ) -> bool:
        with SessionLocal() as session:
            payment = session.get(Payment, payment_id)
            if not payment:
                return False
            payment.party_type     = party_type
            payment.party_name     = party_name.strip()
            payment.reference_type = reference_type
            payment.reference_no   = reference_no.strip()
            payment.payment_mode   = payment_mode
            payment.total_amount   = round(float(total_amount), 2)
            payment.paid_amount    = round(float(paid_amount), 2)
            payment.balance_amount = round(float(total_amount) - float(paid_amount), 2)
            payment.remarks        = remarks.strip()
            session.commit()
            return True

    # ── Delete ────────────────────────────────────────────────────────────────
    def delete_payment(self, payment_id: int) -> bool:
        with SessionLocal() as session:
            payment = session.get(Payment, payment_id)
            if not payment:
                return False
            session.delete(payment)
            session.commit()
            return True

    # ── Stats ─────────────────────────────────────────────────────────────────
    def get_total_collected(self) -> float:
        with SessionLocal() as session:
            result = session.query(
                func.coalesce(func.sum(Payment.paid_amount), 0)
            ).scalar()
            return float(result)

    def get_total_pending(self) -> float:
        with SessionLocal() as session:
            result = session.query(
                func.coalesce(func.sum(Payment.balance_amount), 0)
            ).scalar()
            return float(result)