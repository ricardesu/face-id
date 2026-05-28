from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.activity_log import ActivityLog
from models.user import User
from schemas import ActivityLogRead, AdminSummary, UserRead
from services.security import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(user: User) -> None:
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")


def online_cutoff() -> datetime:
    return datetime.utcnow() - timedelta(minutes=5)


@router.get("/summary", response_model=AdminSummary)
def summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> AdminSummary:
    require_admin(current_user)
    cutoff = online_cutoff()
    users = db.query(User).order_by(User.created_at.desc()).all()
    logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(50).all()
    online = sum(1 for user in users if user.last_seen_at and user.last_seen_at >= cutoff)

    return AdminSummary(
        total_users=len(users),
        online_users=online,
        offline_users=max(0, len(users) - online),
        students=sum(1 for user in users if user.role == "student"),
        teachers=sum(1 for user in users if user.role == "teacher"),
        admins=sum(1 for user in users if user.role == "admin"),
        recent_logs=[ActivityLogRead.model_validate(log) for log in logs],
        users=[UserRead.model_validate(user) for user in users],
    )


@router.get("/logs", response_model=list[ActivityLogRead])
def logs(
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ActivityLogRead]:
    require_admin(current_user)
    safe_limit = max(1, min(limit, 300))
    records = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(safe_limit).all()
    return [ActivityLogRead.model_validate(record) for record in records]
