from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    Text
)
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Expense(Base):

    __tablename__ = "expenses"

    # Primary Key
    expense_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Basic Details
    expense_no = Column(
        String(30),
        unique=True,
        nullable=False
    )

    expense_date = Column(
        DateTime,
        default=datetime.now
    )

    category = Column(
        String(100)
    )

    expense_name = Column(
        String(150)
    )

    amount = Column(
        Numeric(12, 2),
        default=0
    )

    payment_mode = Column(
        String(50),
        default="Cash"
    )

    remarks = Column(
        Text
    )

    # Audit Fields
    created_at = Column(
        DateTime,
        default=datetime.now
    )

    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now
    )

    def __repr__(self):
        return (
            f"<Expense "
            f"no={self.expense_no} "
            f"amount={self.amount}>"
        )