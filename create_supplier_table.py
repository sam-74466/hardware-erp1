from database.connection import engine

from app.suppliers.supplier_model import Base

Base.metadata.create_all(
    bind=engine
)

print(
    "Supplier Table Created"
)