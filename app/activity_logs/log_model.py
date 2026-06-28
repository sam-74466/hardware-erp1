from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class ActivityLog(Base):

    __tablename__ = "activity_logs"

    log_id        = Column(Integer, primary_key=True, autoincrement=True)
    activity_date = Column(DateTime, default=datetime.now, index=True)
    module        = Column(String(100), index=True)
    action        = Column(String(100))
    reference     = Column(String(100))
    user          = Column(String(100))   # who performed the action
    details       = Column(Text)

    def __repr__(self):
        return f"<ActivityLog id={self.log_id} module={self.module} action={self.action}>"