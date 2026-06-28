from database.connection import engine

from app.loyalty.loyalty_model import Base

Base.metadata.create_all(
    bind=engine
)

print(
    "✅ Loyalty Table Created"
)