from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Supplier(Base):

    __tablename__ = "suppliers"

    supplier_id     = Column(Integer, primary_key=True, autoincrement=True)
    supplier_name   = Column(String(150), nullable=False)
    mobile          = Column(String(15))
    alternate_mobile= Column(String(15))
    gst_number      = Column(String(20))
    email           = Column(String(100))
    address         = Column(Text)
    city            = Column(String(100))
    pincode         = Column(String(10))
    opening_balance = Column(Numeric(12, 2), default=0)
    notes           = Column(Text)
    created_at      = Column(DateTime, default=datetime.now)
    updated_at      = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Supplier(id={self.supplier_id}, name='{self.supplier_name}')>"