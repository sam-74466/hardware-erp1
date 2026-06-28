# customer_ledger_service.py

from database.connection import SessionLocal

from app.sales.sale_model import Sale
from app.payments.payment_model import Payment


class CustomerLedgerService:

    def get_customer_ledger(
        self,
        customer_name,
        from_date=None,
        to_date=None
    ):

        session = SessionLocal()

        try:

            sales_q = session.query(Sale).filter(
                Sale.customer_name == customer_name
            )

            payments_q = session.query(Payment).filter(
                Payment.party_name == customer_name
            )

            if from_date and to_date:

                sales_q = sales_q.filter(
                    Sale.sale_date >= from_date,
                    Sale.sale_date <= to_date
                )

                payments_q = payments_q.filter(
                    Payment.payment_date >= from_date,
                    Payment.payment_date <= to_date
                )

            sales = sales_q.order_by(
                Sale.sale_date.asc()
            ).all()

            payments = payments_q.order_by(
                Payment.payment_date.asc()
            ).all()

            total_sales = sum(
                float(s.total_amount) for s in sales
            )

            total_paid = sum(
                float(p.paid_amount) for p in payments
            )

            balance = total_sales - total_paid

            sales_entries = [
                {
                    "date": s.sale_date.date(),
                    "type": "Sale",
                    "reference": s.invoice_no,
                    "amount": float(s.total_amount)
                }
                for s in sales
            ]

            payment_entries = [
                {
                    "date": p.payment_date.date(),
                    "type": "Payment",
                    "reference": p.payment_no,
                    "amount": float(p.paid_amount)
                }
                for p in payments
            ]

            return {
                "sales": sales,
                "payments": payments,
                "sales_entries": sales_entries,
                "payment_entries": payment_entries,
                "total_sales": total_sales,
                "total_paid": total_paid,
                "balance": balance
            }

        finally:

            session.close()