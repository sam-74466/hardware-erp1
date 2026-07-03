from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, Text,
    ForeignKey, Boolean
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class Sale(Base):
    """Invoice header — one row per invoice/bill."""

    __tablename__ = "sales"

    sale_id         = Column(Integer, primary_key=True, autoincrement=True)
    invoice_no      = Column(String(30), nullable=False, index=True)
    sale_date       = Column(DateTime, default=datetime.now, index=True)
    customer_name   = Column(String(150), nullable=False)
    customer_mobile = Column(String(20))

    subtotal        = Column(Numeric(12, 2), default=0.00)
    gst_amount      = Column(Numeric(12, 2), default=0.00)
    total_amount    = Column(Numeric(12, 2), default=0.00)

    gst_applied     = Column(Boolean, default=True)   # False = no GST on this invoice

    payment_mode    = Column(String(20), default="Cash")
    notes           = Column(Text)
    created_at      = Column(DateTime, default=datetime.now)

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan",
        order_by="SaleItem.sale_item_id",
    )

    def __repr__(self):
        return (
            f"<Sale invoice={self.invoice_no} "
            f"customer={self.customer_name} "
            f"total={self.total_amount}>"
        )


class SaleItem(Base):
    """One product line inside an invoice."""

    __tablename__ = "sale_items"

    sale_item_id = Column(Integer, primary_key=True, autoincrement=True)
    sale_id      = Column(Integer, ForeignKey("sales.sale_id"), nullable=False, index=True)

    product_id   = Column(Integer)
    product_name = Column(String(150), nullable=False)
    hsn_code     = Column(String(20))
    unit         = Column(String(20), default="PCS")
    gst_percent  = Column(Numeric(5, 2), default=0.00)
    quantity     = Column(Integer, nullable=False)
    rate         = Column(Numeric(10, 2), nullable=False)
    subtotal     = Column(Numeric(10, 2), default=0.00)
    gst_amount   = Column(Numeric(10, 2), default=0.00)
    total_amount = Column(Numeric(10, 2), default=0.00)

    sale = relationship("Sale", back_populates="items")

    def __repr__(self):
        return f"<SaleItem product={self.product_name} qty={self.quantity}>"