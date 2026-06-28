from database.connection import engine
from app.settings.settings_model import Base

Base.metadata.create_all(bind=engine)

print("✅ Settings table created")