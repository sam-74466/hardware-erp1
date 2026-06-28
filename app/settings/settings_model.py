from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Setting(Base):
    __tablename__ = "settings"

    setting_id = Column(Integer, primary_key=True)

    company_name = Column(String(200))

    admin_id = Column(String(50))

    admin_password = Column(String(100))