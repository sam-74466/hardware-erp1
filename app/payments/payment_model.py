from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Payment(Base):

    __tablename__ = "payments"

    payment_id     = Column(Integer, primary_key=True, autoincrement=True)
    payment_no     = Column(String(30), unique=True, nullable=False)
    payment_date   = Column(DateTime, default=datetime.now)
    party_type     = Column(String(20))
    party_name     = Column(String(150))
    reference_type = Column(String(20))
    reference_no   = Column(String(50))
    payment_mode   = Column(String(50))
    total_amount   = Column(Numeric(12, 2), default=0)
    paid_amount    = Column(Numeric(12, 2), default=0)
    balance_amount = Column(Numeric(12, 2), default=0)
    remarks        = Column(Text)
    created_at     = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Payment {self.payment_no} {self.party_name}>"