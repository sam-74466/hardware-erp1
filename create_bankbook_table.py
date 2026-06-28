from database.connection import engine

from app.bankbook.bankbook_model import Base

Base.metadata.create_all(bind=engine)

print("✅ BankBook Table Created")