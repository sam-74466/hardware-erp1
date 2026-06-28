from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Product(Base):

    __tablename__ = "products"

    product_id      = Column(Integer, primary_key=True, autoincrement=True)
    product_name    = Column(String(150), nullable=False)
    category        = Column(String(100))
    brand           = Column(String(100))
    unit            = Column(String(20), default="PCS")
    barcode         = Column(String(50))
    hsn_code        = Column(String(20))
    gst_percent     = Column(Numeric(5, 2), default=0.00)
    purchase_price  = Column(Numeric(10, 2), default=0.00)
    selling_price   = Column(Numeric(10, 2), default=0.00)
    stock_quantity  = Column(Integer, default=0)
    min_stock_alert = Column(Integer, default=10)
    description     = Column(Text)
    created_at      = Column(DateTime, default=datetime.now)
    updated_at      = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Product(id={self.product_id}, name='{self.product_name}', stock={self.stock_quantity})>"

    @property
    def is_low_stock(self) -> bool:
        return int(self.stock_quantity or 0) <= int(self.min_stock_alert or 0)

    @property
    def profit_margin(self) -> float:
        pp = float(self.purchase_price or 0)
        sp = float(self.selling_price or 0)
        if pp <= 0:
            return 0.0
        return round(((sp - pp) / pp) * 100, 2)

    @property
    def profit_amount(self) -> float:
        return round(float(self.selling_price or 0) - float(self.purchase_price or 0), 2)

    @property
    def stock_value(self) -> float:
        return round(float(self.purchase_price or 0) * int(self.stock_quantity or 0), 2)