from database.connection import engine

from app.expenses.expense_model import Base

Base.metadata.create_all(
    bind=engine
)

print("✅ Expenses Table Created")