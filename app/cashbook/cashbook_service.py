from database.connection import SessionLocal

from app.cashbook.cashbook_model import CashBook


class CashBookService:

    def add_entry(
        self,
        transaction_type,
        category,
        reference_no,
        cash_in,
        cash_out,
        remarks
    ):

        session = SessionLocal()

        try:

            entry = CashBook(
                transaction_type=transaction_type,
                category=category,
                reference_no=reference_no,
                cash_in=cash_in,
                cash_out=cash_out,
                remarks=remarks
            )

            session.add(entry)

            session.commit()

        finally:

            session.close()

    def get_all_entries(self):

        session = SessionLocal()

        try:

            return (
                session.query(CashBook)
                .order_by(
                    CashBook.cashbook_id.desc()
                )
                .all()
            )

        finally:

            session.close()