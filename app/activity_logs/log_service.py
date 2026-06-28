from contextlib import contextmanager
from database.connection import SessionLocal
from app.activity_logs.log_model import ActivityLog


@contextmanager
def _session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


class ActivityLogService:

    def add_log(
        self,
        module: str,
        action: str,
        reference: str = "",
        details: str = "",
        user: str = "Admin",
    ) -> None:
        with _session() as db:
            db.add(ActivityLog(
                module    = module,
                action    = action,
                reference = reference or None,
                details   = details or None,
                user      = user or None,
            ))

    def get_all_logs(self) -> list[ActivityLog]:
        with _session() as db:
            return (
                db.query(ActivityLog)
                .order_by(ActivityLog.log_id.desc())
                .all()
            )

    def get_logs_by_module(self, module: str) -> list[ActivityLog]:
        with _session() as db:
            return (
                db.query(ActivityLog)
                .filter(ActivityLog.module == module)
                .order_by(ActivityLog.log_id.desc())
                .all()
            )

    def search_logs(self, keyword: str) -> list[ActivityLog]:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            return (
                db.query(ActivityLog)
                .filter(
                    ActivityLog.module.ilike(kw)
                    | ActivityLog.action.ilike(kw)
                    | ActivityLog.reference.ilike(kw)
                    | ActivityLog.details.ilike(kw)
                    | ActivityLog.user.ilike(kw)
                )
                .order_by(ActivityLog.log_id.desc())
                .all()
            )

    def clear_all_logs(self) -> None:
        with _session() as db:
            db.query(ActivityLog).delete()

    def delete_log(self, log_id: int) -> None:
        with _session() as db:
            log = db.get(ActivityLog, log_id)
            if log:
                db.delete(log)