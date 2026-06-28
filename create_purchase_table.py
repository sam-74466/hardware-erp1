from database.connection import engine
from app.purchases.purchase_model import Base

Base.metadata.create_all(
    bind=engine
)

print(
    "Purchase table created successfully"
)