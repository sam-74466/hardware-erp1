from sqlalchemy import func, or_
from database.connection import SessionLocal
from app.loyalty.loyalty_model import Loyalty


class LoyaltyService:

    def add_points(self, customer_name: str, points: int, mobile: str = "") -> None:
        if not customer_name or points <= 0:
            return
        with SessionLocal() as session:
            customer = (
                session.query(Loyalty)
                .filter(Loyalty.customer_name == customer_name)
                .first()
            )
            if customer:
                customer.points        = float(customer.points or 0) + points
                customer.total_earned  = float(customer.total_earned or 0) + points
                if mobile and not customer.mobile:
                    customer.mobile = mobile
            else:
                customer = Loyalty(
                    customer_name  = customer_name.strip(),
                    mobile         = mobile.strip(),
                    points         = points,
                    total_earned   = points,
                    total_redeemed = 0,
                )
                session.add(customer)
            session.commit()

    def redeem_points(self, customer_name: str, points: int) -> bool:
        with SessionLocal() as session:
            customer = (
                session.query(Loyalty)
                .filter(Loyalty.customer_name == customer_name)
                .first()
            )
            if not customer:
                raise ValueError(f"Customer '{customer_name}' not found in loyalty program")
            current = float(customer.points or 0)
            if current < points:
                raise ValueError(f"Insufficient points. Available: {current:.0f}")
            customer.points         = current - points
            customer.total_redeemed = float(customer.total_redeemed or 0) + points
            session.commit()
            return True

    def get_all(self) -> list:
        with SessionLocal() as session:
            items = (
                session.query(Loyalty)
                .order_by(Loyalty.points.desc())
                .all()
            )
            session.expunge_all()
            return items

    def get_by_customer(self, customer_name: str):
        with SessionLocal() as session:
            item = (
                session.query(Loyalty)
                .filter(Loyalty.customer_name.ilike(f"%{customer_name}%"))
                .first()
            )
            if item:
                session.expunge(item)
            return item

    def search(self, keyword: str) -> list:
        kw = f"%{keyword}%"
        with SessionLocal() as session:
            items = (
                session.query(Loyalty)
                .filter(
                    or_(
                        Loyalty.customer_name.ilike(kw),
                        Loyalty.mobile.ilike(kw),
                    )
                )
                .order_by(Loyalty.points.desc())
                .all()
            )
            session.expunge_all()
            return items

    def delete(self, loyalty_id: int) -> bool:
        with SessionLocal() as session:
            item = session.get(Loyalty, loyalty_id)
            if not item:
                return False
            session.delete(item)
            session.commit()
            return True

    def get_total_points_issued(self) -> float:
        with SessionLocal() as session:
            result = session.query(
                func.coalesce(func.sum(Loyalty.total_earned), 0)
            ).scalar()
            return float(result)

    def get_total_points_balance(self) -> float:
        with SessionLocal() as session:
            result = session.query(
                func.coalesce(func.sum(Loyalty.points), 0)
            ).scalar()
            return float(result)