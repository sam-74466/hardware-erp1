from database.connection import engine

from app.quotations.quotation_model import Base

Base.metadata.create_all(
    bind=engine
)

print("✅ Quotation Table Created")