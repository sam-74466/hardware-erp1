from database.connection import engine
from app.auth.user_model import User

print("Creating users table...")

User.__table__.create(
    bind=engine,
    checkfirst=True
)

print("Users table created successfully.")