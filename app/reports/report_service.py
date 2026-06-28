from contextlib import contextmanager
from datetime import date, datetime, timedelta

from database.connection import SessionLocal
from app.products.product_model import Product
from app.customers.customer_model import Customer
from app.suppliers.supplier_model import Supplier
from app.sales.sale_model import Sale
from app.purchases.purchase_model import Purchase
from app.expenses.expense_model import Expense
from app.cashbook.cashbook_model import CashBook
from app.bankbook.bankbook_model import BankBook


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


class ReportService:

    def get_dashboard_data(self) -> dict:
        with _session() as db:
            total_products  = db.query(Product).count()
            total_customers = db.query(Customer).count()
            total_suppliers = db.query(Supplier).count()

            sales      = db.query(Sale).all()
            purchases  = db.query(Purchase).all()
            expenses   = db.query(Expense).all()
            cash_entries = db.query(CashBook).all()
            bank_entries = db.query(BankBook).all()

            total_sales    = sum(float(s.total_amount or 0) for s in sales)
            total_purchase = sum(float(p.total_amount or 0) for p in purchases)
            total_expense  = sum(float(e.amount or 0) for e in expenses)
            cash_balance   = sum(float(c.cash_in or 0) - float(c.cash_out or 0) for c in cash_entries)
            bank_balance   = sum(float(b.bank_in or 0) - float(b.bank_out or 0) for b in bank_entries)
            profit         = total_sales - total_purchase - total_expense

            return {
                "products":  total_products,
                "customers": total_customers,
                "suppliers": total_suppliers,
                "sales":     total_sales,
                "purchase":  total_purchase,
                "expense":   total_expense,
                "cash":      cash_balance,
                "bank":      bank_balance,
                "profit":    profit,
            }

    def get_dashboard_data_for_period(
        self,
        from_date: date,
        to_date: date,
    ) -> dict:
        """Same as get_dashboard_data but filtered by date range."""
        with _session() as db:
            dt_from = datetime.combine(from_date, datetime.min.time())
            dt_to   = datetime.combine(to_date,   datetime.max.time())

            def _sum(model, amount_col, date_col="created_at"):
                rows = (
                    db.query(model)
                    .filter(
                        getattr(model, date_col) >= dt_from,
                        getattr(model, date_col) <= dt_to,
                    )
                    .all()
                )
                return rows, sum(float(getattr(r, amount_col) or 0) for r in rows)

            sales,     total_sales    = _sum(Sale,     "total_amount")
            purchases, total_purchase = _sum(Purchase, "total_amount")
            expenses,  total_expense  = _sum(Expense,  "amount")

            cash_rows = (
                db.query(CashBook)
                .filter(CashBook.entry_date >= dt_from, CashBook.entry_date <= dt_to)
                .all()
            )
            bank_rows = (
                db.query(BankBook)
                .filter(BankBook.entry_date >= dt_from, BankBook.entry_date <= dt_to)
                .all()
            )

            cash_balance = sum(float(c.cash_in or 0) - float(c.cash_out or 0) for c in cash_rows)
            bank_balance = sum(float(b.bank_in or 0) - float(b.bank_out or 0) for b in bank_rows)
            profit       = total_sales - total_purchase - total_expense

            return {
                "sales":    total_sales,
                "purchase": total_purchase,
                "expense":  total_expense,
                "cash":     cash_balance,
                "bank":     bank_balance,
                "profit":   profit,
                "sale_count":     len(sales),
                "purchase_count": len(purchases),
                "expense_count":  len(expenses),
            }

    def get_sales_by_day(self, days: int = 30) -> list[dict]:
        """Returns daily sales totals for the last `days` days."""
        with _session() as db:
            from_dt = datetime.now() - timedelta(days=days)
            sales = (
                db.query(Sale)
                .filter(Sale.created_at >= from_dt)
                .all()
            )
            by_day: dict[str, float] = {}
            for s in sales:
                key = s.created_at.strftime("%d-%m") if s.created_at else "?"
                by_day[key] = by_day.get(key, 0) + float(s.total_amount or 0)
            return [{"date": k, "amount": v} for k, v in sorted(by_day.items())]

    def get_top_customers(self, limit: int = 10) -> list[dict]:
        """Returns customers ranked by total purchase value."""
        with _session() as db:
            sales = db.query(Sale).all()
            by_customer: dict[str, float] = {}
            for s in sales:
                name = s.customer_name or "Walk-in"
                by_customer[name] = by_customer.get(name, 0) + float(s.total_amount or 0)
            ranked = sorted(by_customer.items(), key=lambda x: x[1], reverse=True)
            return [{"customer": k, "total": v} for k, v in ranked[:limit]]

    def get_expense_by_category(self) -> list[dict]:
        """Returns expenses grouped by category."""
        with _session() as db:
            expenses = db.query(Expense).all()
            by_cat: dict[str, float] = {}
            for e in expenses:
                cat = e.category or "Uncategorised"
                by_cat[cat] = by_cat.get(cat, 0) + float(e.amount or 0)
            return [{"category": k, "amount": v}
                    for k, v in sorted(by_cat.items(), key=lambda x: x[1], reverse=True)]

    def get_low_stock_summary(self) -> list[Product]:
        with _session() as db:
            return [p for p in db.query(Product).all() if p.is_low_stock]