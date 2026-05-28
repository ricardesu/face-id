from pathlib import Path

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app import face_engine
from app.models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def find_user_by_credentials(db: Session, passport_series: str, login: str) -> User | None:
    return (
        db.query(User)
        .filter(
            User.passport_series == passport_series.strip().upper(),
            User.login == login.strip(),
        )
        .first()
    )


def verify_face_for_user(user: User, image_path: Path) -> tuple[bool, float | None]:
    if not user.face_registered or not user.face_template_path:
        return False, None

    template_path = Path(user.face_template_path)
    if not template_path.exists():
        return False, None

    known_template = face_engine.load_encoding(template_path)
    unknown_template = face_engine.encode_face(image_path)
    return face_engine.compare_faces(known_template, unknown_template)
