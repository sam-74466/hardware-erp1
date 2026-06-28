from database.connection import SessionLocal
from app.settings.settings_model import Setting


class SettingsService:

    def create_default_admin(self):
        session = SessionLocal()

        try:
            admin = session.query(Setting).first()

            if not admin:
                admin = Setting(
                    company_name="Pawar Hardware ERP",
                    admin_id="admin",
                    admin_password="admin123"
                )

                session.add(admin)
                session.commit()

        finally:
            session.close()


    def get_admin(self):
        session = SessionLocal()

        try:
            return session.query(Setting).first()

        finally:
            session.close()


    def update_settings(
            self,
            company_name,
            admin_id,
            admin_password):

        session = SessionLocal()

        try:
            setting = session.query(Setting).first()

            if setting:
                setting.company_name = company_name
                setting.admin_id = admin_id
                setting.admin_password = admin_password
            else:
                setting = Setting(
                    company_name=company_name,
                    admin_id=admin_id,
                    admin_password=admin_password
                )

                session.add(setting)

            session.commit()

        finally:
            session.close()
    def has_admin(self):
        session = SessionLocal()

        try:
            return session.query(Setting).count() > 0

        finally:
            session.close()