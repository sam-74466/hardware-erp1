from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Loyalty(Base):

    __tablename__ = "loyalty"

    loyalty_id    = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String(150), nullable=False)
    mobile        = Column(String(20), default="")
    points        = Column(Numeric(10, 2), default=0)
    total_earned  = Column(Numeric(10, 2), default=0)
    total_redeemed= Column(Numeric(10, 2), default=0)
    notes         = Column(Text)
    created_at    = Column(DateTime, default=datetime.now)
    updated_at    = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Loyalty customer={self.customer_name} points={self.points}>"