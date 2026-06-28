from database.connection import SessionLocal

from app.purchases.purchase_model import Purchase


class PurchaseHistoryService:

    def get_all_purchases(self):

        session = SessionLocal()

        try:

            return (
                session.query(Purchase)
                .order_by(
                    Purchase.purchase_id.desc()
                )
                .all()
            )

        finally:

            session.close()

    def search_purchases(
        self,
        keyword
    ):

        session = SessionLocal()

        try:

            return (
                session.query(Purchase)
                .filter(
                    Purchase.supplier_name.ilike(
                        f"%{keyword}%"
                    )
                )
                .all()
            )

        finally:

            session.close()