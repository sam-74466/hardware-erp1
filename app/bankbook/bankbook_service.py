from sqlalchemy import func
from database.connection import SessionLocal
from app.bankbook.bankbook_model import BankBook


class BankBookService:

    def add_entry(self, transaction_type, category, reference_no, bank_in, bank_out, remarks):
        with SessionLocal() as session:
            entry = BankBook(
                transaction_type=transaction_type,
                category=category,
                reference_no=reference_no,
                bank_in=bank_in or 0,
                bank_out=bank_out or 0,
                remarks=remarks,
            )
            session.add(entry)
            session.commit()
            session.refresh(entry)
            return entry.bankbook_id

    def get_all_entries(self):
        with SessionLocal() as session:
            entries = (
                session.query(BankBook)
                .order_by(BankBook.bankbook_id.desc())
                .all()
            )
            session.expunge_all()
            return entries

    def get_entries_by_type(self, transaction_type: str):
        with SessionLocal() as session:
            entries = (
                session.query(BankBook)
                .filter(BankBook.transaction_type == transaction_type)
                .order_by(BankBook.bankbook_id.desc())
                .all()
            )
            session.expunge_all()
            return entries

    def search_entries(self, keyword: str):
        kw = f"%{keyword}%"
        with SessionLocal() as session:
            entries = (
                session.query(BankBook)
                .filter(
                    BankBook.category.ilike(kw)
                    | BankBook.reference_no.ilike(kw)
                    | BankBook.remarks.ilike(kw)
                )
                .order_by(BankBook.bankbook_id.desc())
                .all()
            )
            session.expunge_all()
            return entries

    def get_balance(self):
        with SessionLocal() as session:
            row = session.query(
                func.coalesce(func.sum(BankBook.bank_in), 0),
                func.coalesce(func.sum(BankBook.bank_out), 0),
            ).one()
            total_in = float(row[0])
            total_out = float(row[1])
            return total_in, total_out, total_in - total_out

    def update_entry(self, bankbook_id: int, **kwargs):
        with SessionLocal() as session:
            entry = session.get(BankBook, bankbook_id)
            if not entry:
                return False
            for key, value in kwargs.items():
                if hasattr(entry, key):
                    setattr(entry, key, value)
            session.commit()
            return True

    def delete_entry(self, bankbook_id: int):
        with SessionLocal() as session:
            entry = session.get(BankBook, bankbook_id)
            if not entry:
                return False
            session.delete(entry)
            session.commit()
            return True