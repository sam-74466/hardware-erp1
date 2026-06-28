from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Quotation(Base):

    __tablename__ = "quotations"

    quotation_id   = Column(Integer, primary_key=True, autoincrement=True)
    quotation_no   = Column(String(30), unique=True)
    quotation_date = Column(DateTime, default=datetime.now)
    valid_until    = Column(DateTime)
    customer_name  = Column(String(150))
    mobile         = Column(String(20))
    email          = Column(String(100))
    address        = Column(Text)
    product_name   = Column(String(150))
    quantity       = Column(Integer)
    rate           = Column(Numeric(12, 2))
    gst_percent    = Column(Numeric(5, 2))
    subtotal       = Column(Numeric(12, 2))
    gst_amount     = Column(Numeric(12, 2))
    total_amount   = Column(Numeric(12, 2))
    notes          = Column(Text)
    status         = Column(String(50), default="Draft")
    created_at     = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Quotation {self.quotation_no} {self.customer_name}>"