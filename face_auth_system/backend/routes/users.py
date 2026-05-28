from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas import DashboardStats, UserRead
from services.security import get_current_user

router = APIRouter(tags=["users"])


def require_teacher(user: User) -> None:
    if user.role not in {"teacher", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Teacher or admin role required")


@router.get("/students", response_model=list[UserRead])
def students(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[UserRead]:
    require_teacher(current_user)
    users = db.query(User).filter(User.role == "student").order_by(User.fullname).all()
    return [UserRead.model_validate(user) for user in users]


@router.get("/teachers", response_model=list[UserRead])
def teachers(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[UserRead]:
    users = db.query(User).filter(User.role == "teacher").order_by(User.fullname).all()
    return [UserRead.model_validate(user) for user in users]


@router.get("/dashboard/stats", response_model=DashboardStats)
def dashboard_stats(current_user: User = Depends(get_current_user)) -> DashboardStats:
    if current_user.role == "admin":
        return DashboardStats(attendance=100, subjects=["Administration"], groups=[])
    if current_user.role == "student":
        return DashboardStats(
            attendance=92,
            subjects=["Computer Vision", "Databases", "Academic English", "Algorithms"],
        )
    return DashboardStats(
        attendance=100,
        subjects=["Computer Vision", "AI Systems", "Software Engineering"],
        groups=["CS-21-01", "CS-22-02", "AI-23-01"],
    )
