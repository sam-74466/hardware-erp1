from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Sale(Base):

    __tablename__ = "sales"

    sale_id       = Column(Integer, primary_key=True, autoincrement=True)
    invoice_no    = Column(String(30), unique=True, nullable=False, index=True)
    sale_date     = Column(DateTime, default=datetime.now, index=True)
    customer_name = Column(String(150), nullable=False)
    product_name  = Column(String(150), nullable=False)
    hsn_code      = Column(String(20))
    unit          = Column(String(20), default="PCS")
    gst_percent   = Column(Numeric(5, 2), default=0.00)
    quantity      = Column(Integer, nullable=False)
    rate          = Column(Numeric(10, 2), nullable=False)
    subtotal      = Column(Numeric(10, 2), default=0.00)
    gst_amount    = Column(Numeric(10, 2), default=0.00)
    total_amount  = Column(Numeric(10, 2), default=0.00)
    payment_mode  = Column(String(20), default="Cash")
    notes         = Column(Text)
    created_at    = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return (
            f"<Sale invoice={self.invoice_no} "
            f"customer={self.customer_name} "
            f"total={self.total_amount}>"
        )