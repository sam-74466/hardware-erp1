# profit_loss_service.py

from database.connection import SessionLocal

from app.sales.sale_model import Sale
from app.purchases.purchase_model import Purchase
from app.expenses.expense_model import Expense

from sqlalchemy import func


class ProfitLossService:

    def get_summary(self, from_date=None, to_date=None):

        session = SessionLocal()

        try:

            sales_q = session.query(Sale)
            purchase_q = session.query(Purchase)
            expense_q = session.query(Expense)

            if from_date and to_date:

                sales_q = sales_q.filter(
                    Sale.sale_date >= from_date,
                    Sale.sale_date <= to_date
                )

                purchase_q = purchase_q.filter(
                    Purchase.purchase_date >= from_date,
                    Purchase.purchase_date <= to_date
                )

                expense_q = expense_q.filter(
                    Expense.expense_date >= from_date,
                    Expense.expense_date <= to_date
                )

            total_sales = sum(
                float(s.total_amount or 0) for s in sales_q.all()
            )

            total_purchase = sum(
                float(p.total_amount or 0) for p in purchase_q.all()
            )

            total_expense = sum(
                float(e.amount or 0) for e in expense_q.all()
            )

            output_gst = sum(
                float(getattr(s, "gst_amount", 0) or 0)
                for s in sales_q.all()
            )

            input_gst = sum(
                float(getattr(p, "gst_amount", 0) or 0)
                for p in purchase_q.all()
            )

            gst_payable = output_gst - input_gst

            profit = (
                total_sales
                - total_purchase
                - total_expense
            )

            monthly = self._monthly_breakdown(
                sales_q.all(),
                purchase_q.all(),
                expense_q.all()
            )

            return {
                "sales": total_sales,
                "purchase": total_purchase,
                "expense": total_expense,
                "profit": profit,
                "output_gst": output_gst,
                "input_gst": input_gst,
                "gst_payable": gst_payable,
                "monthly": monthly
            }

        finally:

            session.close()

    def _monthly_breakdown(self, sales, purchases, expenses):

        months = {}

        for s in sales:
            key = s.sale_date.strftime("%Y-%m")
            months.setdefault(key, {"sales": 0, "purchase": 0, "expense": 0})
            months[key]["sales"] += float(s.total_amount or 0)

        for p in purchases:
            key = p.purchase_date.strftime("%Y-%m")
            months.setdefault(key, {"sales": 0, "purchase": 0, "expense": 0})
            months[key]["purchase"] += float(p.total_amount or 0)

        for e in expenses:
            key = e.expense_date.strftime("%Y-%m")
            months.setdefault(key, {"sales": 0, "purchase": 0, "expense": 0})
            months[key]["expense"] += float(e.amount or 0)

        return dict(sorted(months.items()))