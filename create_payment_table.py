from database.connection import engine

from app.payments.payment_model import Base

Base.metadata.create_all(bind=engine)

print("✅ Payments Table Created")