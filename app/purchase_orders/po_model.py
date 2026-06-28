from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class PurchaseOrder(Base):

    __tablename__ = "purchase_orders"

    po_id         = Column(Integer, primary_key=True, autoincrement=True)
    po_no         = Column(String(30), unique=True, index=True)
    po_date       = Column(DateTime, default=datetime.now, index=True)

    # Supplier
    supplier_name = Column(String(150))
    supplier_gstin= Column(String(20))
    supplier_addr = Column(String(255))
    supplier_mobile = Column(String(15))

    # Item (single-line PO — extend to PO items table for multi-item)
    product_name  = Column(String(150))
    hsn_code      = Column(String(20))
    quantity      = Column(Integer)
    unit          = Column(String(20), default="PCS")
    rate          = Column(Numeric(12, 2))
    gst_percent   = Column(Numeric(5, 2), default=0)
    gst_amount    = Column(Numeric(12, 2), default=0)
    total_amount  = Column(Numeric(12, 2))          # subtotal + GST

    delivery_date = Column(DateTime)
    remarks       = Column(Text)

    status        = Column(String(50), default="Draft")   # Draft / Sent / Received / Cancelled
    created_at    = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<PurchaseOrder po_no={self.po_no} status={self.status}>"