from datetime import datetime

from sqlalchemy.orm import Session

from models.activity_log import ActivityLog
from models.user import User


def touch_user(db: Session, user: User) -> None:
    user.last_seen_at = datetime.utcnow()
    db.add(user)


def log_activity(
    db: Session,
    action: str,
    detail: str = "",
    user: User | None = None,
    ip_address: str | None = None,
) -> None:
    db.add(
        ActivityLog(
            user_id=user.id if user else None,
            action=action,
            detail=detail[:2000],
            ip_address=ip_address,
        )
    )
