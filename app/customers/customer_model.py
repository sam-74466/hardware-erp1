from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Customer(Base):

    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    mobile = Column(String(15))

    gst_number = Column(String(20))

    address = Column(String)