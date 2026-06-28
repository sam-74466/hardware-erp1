# supplier_ledger_service.py

from database.connection import SessionLocal

from app.purchases.purchase_model import Purchase
from app.payments.payment_model import Payment


class SupplierLedgerService:

    def get_supplier_ledger(
        self,
        supplier_name,
        from_date=None,
        to_date=None
    ):

        session = SessionLocal()

        try:

            purchases_q = session.query(Purchase).filter(
                Purchase.supplier_name.ilike(f"%{supplier_name}%")
            )

            payments_q = session.query(Payment).filter(
                Payment.party_name.ilike(f"%{supplier_name}%")
            )

            if from_date and to_date:

                purchases_q = purchases_q.filter(
                    Purchase.purchase_date >= from_date,
                    Purchase.purchase_date <= to_date
                )

                payments_q = payments_q.filter(
                    Payment.payment_date >= from_date,
                    Payment.payment_date <= to_date
                )

            purchases = purchases_q.order_by(
                Purchase.purchase_date.asc()
            ).all()

            payments = payments_q.order_by(
                Payment.payment_date.asc()
            ).all()

            total_purchase = sum(
                float(p.total_amount or 0) for p in purchases
            )

            total_paid = sum(
                float(p.paid_amount or 0) for p in payments
            )

            balance = total_purchase - total_paid

            purchase_entries = [
                {
                    "date": p.purchase_date.date(),
                    "type": "Purchase",
                    "reference": p.purchase_no,
                    "amount": float(p.total_amount or 0)
                }
                for p in purchases
            ]

            payment_entries = [
                {
                    "date": p.payment_date.date(),
                    "type": "Payment",
                    "reference": p.payment_no,
                    "amount": float(p.paid_amount or 0)
                }
                for p in payments
            ]

            return {
                "purchases": purchases,
                "payments": payments,
                "purchase_entries": purchase_entries,
                "payment_entries": payment_entries,
                "total_purchase": total_purchase,
                "total_paid": total_paid,
                "balance": balance
            }

        finally:

            session.close()