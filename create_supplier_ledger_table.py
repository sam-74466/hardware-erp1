from database.connection import engine

from app.supplier_ledger.supplier_ledger_model import Base

Base.metadata.create_all(
    bind=engine
)

print(
    "✅ Supplier Ledger Table Created"
)