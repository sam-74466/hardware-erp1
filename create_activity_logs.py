from database.connection import engine
from app.activity_logs.log_model import Base

Base.metadata.create_all(bind=engine)

print("✅ Activity Logs table created successfully")