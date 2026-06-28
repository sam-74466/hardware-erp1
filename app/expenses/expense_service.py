from contextlib import contextmanager
from datetime import datetime

from database.connection import SessionLocal
from app.expenses.expense_model import Expense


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


class ExpenseService:

    # ─────────────────────────────────────────────────────
    # EXPENSE NO
    # ─────────────────────────────────────────────────────
    def generate_expense_no(self) -> str:
        with _session() as db:
            count = db.query(Expense).count()
            return f"EXP-{count + 1:04d}"

    # ─────────────────────────────────────────────────────
    # CREATE
    # ─────────────────────────────────────────────────────
    def add_expense(
        self,
        category: str,
        expense_name: str,
        amount: float,
        payment_mode: str,
        remarks: str = "",
    ) -> Expense:
        if not expense_name.strip():
            raise ValueError("Expense name is required.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")

        with _session() as db:
            expense = Expense(
                expense_no   = self.generate_expense_no(),
                category     = category,
                expense_name = expense_name.strip(),
                amount       = amount,
                payment_mode = payment_mode,
                remarks      = remarks.strip() or None,
            )
            db.add(expense)
            db.flush()
            db.refresh(expense)
            db.expunge(expense)
            return expense

    # ─────────────────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────────────────
    def get_all_expenses(self) -> list[Expense]:
        with _session() as db:
            expenses = (
                db.query(Expense)
                .order_by(Expense.expense_id.desc())
                .all()
            )
            db.expunge_all()
            return expenses

    def get_expense_by_id(self, expense_id: int):
        with _session() as db:
            expense = db.get(Expense, expense_id)
            if expense:
                db.expunge(expense)
            return expense

    def search_expenses(self, keyword: str) -> list[Expense]:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            expenses = (
                db.query(Expense)
                .filter(
                    Expense.expense_name.ilike(kw)
                    | Expense.category.ilike(kw)
                    | Expense.expense_no.ilike(kw)
                    | Expense.payment_mode.ilike(kw)
                )
                .order_by(Expense.expense_id.desc())
                .all()
            )
            db.expunge_all()
            return expenses

    def get_expenses_by_category(self, category: str) -> list[Expense]:
        with _session() as db:
            expenses = (
                db.query(Expense)
                .filter(Expense.category == category)
                .order_by(Expense.expense_id.desc())
                .all()
            )
            db.expunge_all()
            return expenses

    # ─────────────────────────────────────────────────────
    # UPDATE
    # ─────────────────────────────────────────────────────
    def update_expense(
        self,
        expense_id: int,
        category: str,
        expense_name: str,
        amount: float,
        payment_mode: str,
        remarks: str = "",
    ) -> Expense:
        if not expense_name.strip():
            raise ValueError("Expense name is required.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")

        with _session() as db:
            expense = db.get(Expense, expense_id)
            if not expense:
                raise LookupError(f"Expense ID {expense_id} not found.")

            expense.category     = category
            expense.expense_name = expense_name.strip()
            expense.amount       = amount
            expense.payment_mode = payment_mode
            expense.remarks      = remarks.strip() or None
            expense.updated_at   = datetime.now()

            db.flush()
            db.refresh(expense)
            db.expunge(expense)
            return expense

    # ─────────────────────────────────────────────────────
    # DELETE
    # ─────────────────────────────────────────────────────
    def delete_expense(self, expense_id: int):
        with _session() as db:
            expense = db.get(Expense, expense_id)
            if not expense:
                raise LookupError(f"Expense ID {expense_id} not found.")
            db.delete(expense)

    # ─────────────────────────────────────────────────────
    # SUMMARY
    # ─────────────────────────────────────────────────────
    def get_category_totals(self) -> dict:
        expenses = self.get_all_expenses()
        totals = {}
        for e in expenses:
            totals[e.category] = totals.get(e.category, 0) + float(e.amount or 0)
        return totals

    def get_total_expense(self) -> float:
        expenses = self.get_all_expenses()
        return sum(float(e.amount or 0) for e in expenses)

    def get_expenses_as_dicts(self) -> list[dict]:
        expenses = self.get_all_expenses()
        return [
            {
                "Expense No":   e.expense_no,
                "Date":         e.expense_date.strftime("%d-%m-%Y") if e.expense_date else "",
                "Category":     e.category,
                "Expense Name": e.expense_name,
                "Amount":       float(e.amount or 0),
                "Payment Mode": e.payment_mode,
                "Remarks":      e.remarks or "",
            }
            for e in expenses
        ]