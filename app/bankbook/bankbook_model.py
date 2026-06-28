from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class BankBook(Base):

    __tablename__ = "bankbook"

    bankbook_id = Column(Integer, primary_key=True, autoincrement=True)
    entry_date = Column(DateTime, default=datetime.now)
    transaction_type = Column(String(20))
    category = Column(String(100))
    reference_no = Column(String(50))
    bank_in = Column(Numeric(12, 2), default=0)
    bank_out = Column(Numeric(12, 2), default=0)
    remarks = Column(Text)

    def __repr__(self):
        return (
            f"<BankBook id={self.bankbook_id} "
            f"type={self.transaction_type} "
            f"in={self.bank_in} out={self.bank_out}>"
        )