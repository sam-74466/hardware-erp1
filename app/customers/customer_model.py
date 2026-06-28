from sqlalchemy import Column, Integer, String, Text, DateTime, Numeric, Boolean
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Customer(Base):

    __tablename__ = "customers"

    customer_id          = Column(Integer, primary_key=True, autoincrement=True)
    name                 = Column(String(100), nullable=False)
    customer_type        = Column(String(20), default="Retail")        # NEW
    mobile               = Column(String(15), nullable=True)
    whatsapp             = Column(String(15), nullable=True)           # NEW
    alternate_mobile     = Column(String(15), nullable=True)
    email                = Column(String(100), nullable=True)
    gst_number           = Column(String(20), nullable=True)
    address              = Column(String(255), nullable=True)
    city                 = Column(String(60), nullable=True)
    pincode              = Column(String(10), nullable=True)
    credit_limit         = Column(Numeric(12, 2), default=0.00)        # NEW
    outstanding_balance  = Column(Numeric(12, 2), default=0.00)        # NEW
    is_active            = Column(Boolean, default=True)               # NEW
    notes                = Column(Text, nullable=True)
    created_at           = Column(DateTime, default=datetime.now)
    updated_at           = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Customer id={self.customer_id} name={self.name}>"