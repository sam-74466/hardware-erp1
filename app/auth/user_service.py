# app/auth/user_service.py
from sqlalchemy import func
from database.connection import SessionLocal
from app.auth.user_model import User
from datetime import datetime


class UserService:

    def create_default_admin(self):
        with SessionLocal() as session:
            if not session.query(User).filter(User.role == "admin").first():
                admin = User(
                    username  = "admin",
                    full_name = "Administrator",
                    role      = "admin",
                    is_active = True,
                )
                admin.set_password("admin123")
                session.add(admin)
                session.commit()

    def login(self, username: str, password: str):
        with SessionLocal() as session:
            user = (
                session.query(User)
                .filter(
                    User.username  == username.strip(),
                    User.is_active == True,
                )
                .first()
            )
            if user and user.check_password(password.strip()):
                # Auto-upgrade legacy plaintext passwords to bcrypt on next login
                if not user.is_password_hashed():
                    user.set_password(password.strip())
                user.last_login = datetime.now()
                session.commit()
                session.expunge(user)
                return user
            return None

    def get_all_users(self) -> list:
        with SessionLocal() as session:
            users = session.query(User).order_by(User.username).all()
            session.expunge_all()
            return users

    def get_user_by_id(self, user_id: int):
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if user:
                session.expunge(user)
            return user

    def add_user(
        self,
        username: str,
        password: str,
        full_name: str = "",
        role: str = "user",
    ) -> bool:
        with SessionLocal() as session:
            existing = (
                session.query(User)
                .filter(User.username == username.strip())
                .first()
            )
            if existing:
                raise ValueError(f"Username '{username}' already exists")
            user = User(
                username  = username.strip(),
                full_name = full_name.strip(),
                role      = role,
                is_active = True,
            )
            user.set_password(password.strip())
            session.add(user)
            session.commit()
            return True

    def update_user(
        self,
        user_id: int,
        username: str,
        full_name: str,
        role: str,
        is_active: bool,
        password: str = "",
    ) -> bool:
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if not user:
                return False
            user.username  = username.strip()
            user.full_name = full_name.strip()
            user.role      = role
            user.is_active = is_active
            if password.strip():
                user.set_password(password.strip())
            session.commit()
            return True

    def delete_user(self, user_id: int) -> bool:
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if not user:
                return False
            if user.role == "admin":
                count = (
                    session.query(func.count(User.user_id))
                    .filter(User.role == "admin")
                    .scalar()
                )
                if count <= 1:
                    raise ValueError("Cannot delete the last admin!")
            session.delete(user)
            session.commit()
            return True

    def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str,
    ) -> bool:
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if not user:
                raise ValueError("User not found")
            if not user.check_password(old_password.strip()):
                raise ValueError("Current password is incorrect")
            user.set_password(new_password.strip())
            session.commit()
            return True