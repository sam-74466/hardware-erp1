from database.connection import engine

from app.cashbook.cashbook_model import Base

Base.metadata.create_all(
    bind=engine
)

print("✅ CashBook Table Created")