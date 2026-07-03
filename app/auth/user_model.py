# app/auth/user_model.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime
import bcrypt

Base = declarative_base()


class User(Base):

    __tablename__ = "users"

    user_id    = Column(Integer, primary_key=True, autoincrement=True)
    username   = Column(String(50), unique=True, nullable=False)
    password   = Column(String(100), nullable=False)   # stores bcrypt hash
    full_name  = Column(String(150), default="")
    role       = Column(String(20), default="user")   # "admin" or "user"
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    last_login = Column(DateTime)

    def __repr__(self):
        return f"<User {self.username} role={self.role}>"

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    # ── Password helpers ─────────────────────────────────────────────────────
    @staticmethod
    def hash_password(plain: str) -> str:
        return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def set_password(self, plain: str):
        self.password = User.hash_password(plain)

    def is_password_hashed(self) -> bool:
        return bool(self.password) and self.password.startswith(("$2a$", "$2b$", "$2y$"))

    def check_password(self, plain: str) -> bool:
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), self.password.encode("utf-8"))
        except (ValueError, TypeError):
            # Handles legacy plaintext passwords already stored in the DB
            return self.password == plain