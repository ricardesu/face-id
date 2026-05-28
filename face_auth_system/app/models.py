from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fullname: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="student")
    passport_series: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    login: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    face_template_path: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    face_registered: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    photo_path: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    encoding_path: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    logs: Mapped[list["Log"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Log(Base):
    __tablename__ = "logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    login_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[str] = mapped_column(String(64), nullable=False)

    user: Mapped[User | None] = relationship(back_populates="logs")
