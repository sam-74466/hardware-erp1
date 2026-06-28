from database.connection import engine

from app.purchase_orders.po_model import Base

Base.metadata.create_all(
    bind=engine
)

print("✅ Purchase Order Table Created")