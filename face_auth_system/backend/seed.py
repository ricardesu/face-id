from sqlalchemy.orm import Session

from models.user import User
from services.security import hash_password


def seed_users(db: Session) -> None:
    """Seed password-login demo accounts. Face ID requires real webcam registration."""
    demo_embedding = "[" + ",".join(["0"] * 1024) + "]"
    seed_data = [
        ("Demo Admin", "A-100", "admin@university.local", "Admin123!", "admin"),
        ("Demo Teacher", "T-100", "teacher@university.local", "Teacher123!", "teacher"),
        ("Demo Student", "S-100", "student@university.local", "Student123!", "student"),
    ]

    changed = False
    for fullname, university_id, email, password, role in seed_data:
        if db.query(User).filter(User.email == email).first():
            continue
        db.add(
            User(
                fullname=fullname,
                university_id=university_id,
                email=email,
                password_hash=hash_password(password),
                role=role,
                face_embedding=demo_embedding,
            )
        )
        changed = True
    if changed:
        db.commit()
