from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from face.recognizer import dumps_embedding, encode_face_from_image, match_face
from models.user import User
from schemas import FaceLoginRequest, FaceProbeResponse, LoginRequest, LoginResponse, RegisterRequest, TokenResponse, UserRead
from services.audit import log_activity, touch_user
from services.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        embedding = encode_face_from_image(payload.face_image)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    user = User(
        fullname=payload.fullname.strip(),
        university_id=payload.university_id.strip(),
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        face_embedding=dumps_embedding(embedding),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or university ID already exists") from exc
    db.refresh(user)
    touch_user(db, user)
    log_activity(db, "user_registered", f"{user.fullname} registered as {user.role}", user, request.client.host if request.client else None)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user), user=UserRead.model_validate(user))


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        log_activity(db, "login_failed", f"Failed password login for {payload.email}", None, request.client.host if request.client else None)
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    touch_user(db, user)
    log_activity(db, "login_success", "Password login", user, request.client.host if request.client else None)
    db.commit()
    db.refresh(user)
    return LoginResponse(access_token=create_access_token(user), user=UserRead.model_validate(user))


@router.post("/face-login", response_model=FaceProbeResponse)
def face_login(payload: FaceLoginRequest, request: Request, db: Session = Depends(get_db)) -> FaceProbeResponse:
    result = match_face(db, payload.frame)
    if not result.user:
        log_activity(db, "face_login_failed", f"{result.message}; confidence={result.confidence:.2f}", None, request.client.host if request.client else None)
        db.commit()
        return FaceProbeResponse(authenticated=False, confidence=result.confidence, message=result.message)

    touch_user(db, result.user)
    log_activity(db, "face_login_success", f"confidence={result.confidence:.2f}", result.user, request.client.host if request.client else None)
    db.commit()
    db.refresh(result.user)
    token = create_access_token(result.user)
    return FaceProbeResponse(
        authenticated=True,
        confidence=result.confidence,
        message=result.message,
        user=UserRead.model_validate(result.user),
        access_token=token,
    )


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(current_user)
