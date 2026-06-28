from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime
)

from sqlalchemy.orm import declarative_base

from datetime import datetime

Base = declarative_base()


class CashBook(Base):

    __tablename__ = "cashbook"

    cashbook_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    entry_date = Column(
        DateTime,
        default=datetime.now
    )

    transaction_type = Column(
        String(20)
    )

    category = Column(
        String(100)
    )

    reference_no = Column(
        String(50)
    )

    cash_in = Column(
        Numeric(12, 2),
        default=0
    )

    cash_out = Column(
        Numeric(12, 2),
        default=0
    )

    remarks = Column(
        String(250)
    )