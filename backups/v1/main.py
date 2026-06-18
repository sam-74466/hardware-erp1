from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric
)

from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Product(Base):

    __tablename__ = "products"

    product_id = Column(
        Integer,
        primary_key=True
    )

    product_name = Column(
        String(150),
        nullable=False
    )

    category = Column(
        String(100)
    )

    brand = Column(
        String(100)
    )

    hsn_code = Column(
        String(20)
    )

    gst_percent = Column(
        Numeric(5, 2)
    )

    purchase_price = Column(
        Numeric(10, 2)
    )

    selling_price = Column(
        Numeric(10, 2)
    )

    stock_quantity = Column(
        Integer,
        default=0
    )