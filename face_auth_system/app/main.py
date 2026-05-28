from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import auth, face_engine
from app.database import get_db, init_db
from app.models import Log, User
from app.utils import ensure_directories, remove_file

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
ENCODING_DIR = BASE_DIR / "encodings"
ALLOWED_ROLES = {"student", "teacher", "admin"}

app = FastAPI(title="Adaptive FaceAuth University System")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.on_event("startup")
async def startup() -> None:
    ensure_directories(UPLOAD_DIR, ENCODING_DIR)
    init_db()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html")


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, enrolled: int = 0) -> HTMLResponse:
    return templates.TemplateResponse(request, "login.html", {"enrolled": bool(enrolled)})


@app.get("/enroll", response_class=HTMLResponse)
async def enroll_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "enroll.html")


@app.post("/enroll/face")
async def enroll_face(payload: dict, db: Session = Depends(get_db)) -> JSONResponse:
    passport_series = str(payload.get("passport_series", "")).strip().upper()
    login = str(payload.get("login", "")).strip()
    password = str(payload.get("password", ""))
    image = str(payload.get("image", ""))

    user = _require_credential_user(db, passport_series, login, password)
    frame_path = face_engine.save_camera_frame(image, UPLOAD_DIR)
    try:
        template = face_engine.encode_face(frame_path)
        template_path = ENCODING_DIR / f"{passport_series}_{user.id}.npy"
        face_engine.save_encoding(template, template_path)
    except ValueError as exc:
        remove_file(frame_path)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    user.face_template_path = str(template_path)
    user.face_registered = True
    db.add(Log(user_id=user.id, status="face_id_enrolled"))
    db.commit()
    remove_file(frame_path)
    return JSONResponse({"ok": True, "redirect": "/login?enrolled=1"})


@app.post("/login/face")
async def login_face(payload: dict, db: Session = Depends(get_db)) -> JSONResponse:
    passport_series = str(payload.get("passport_series", "")).strip().upper()
    login = str(payload.get("login", "")).strip()
    password = str(payload.get("password", ""))
    image = str(payload.get("image", ""))

    user = _require_credential_user(db, passport_series, login, password)
    if not user.face_registered:
        db.add(Log(user_id=user.id, status="denied face_id_not_enrolled"))
        db.commit()
        raise HTTPException(status_code=403, detail="Face ID еще не привязан. Сначала пройдите активацию.")

    frame_path = face_engine.save_camera_frame(image, UPLOAD_DIR)
    try:
        matched, distance = auth.verify_face_for_user(user, frame_path)
    except ValueError as exc:
        remove_file(frame_path)
        db.add(Log(user_id=user.id, status="face_not_found"))
        db.commit()
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    remove_file(frame_path)
    if not matched:
        db.add(Log(user_id=user.id, status=f"denied distance={distance}"))
        db.commit()
        raise HTTPException(status_code=401, detail="Face ID не совпал с данными удостоверения.")

    login_time = datetime.utcnow()
    db.add(Log(user_id=user.id, login_time=login_time, status=f"success distance={distance:.4f}"))
    db.commit()
    return JSONResponse({"ok": True, "redirect": f"/dashboard/{user.id}", "distance": distance})


@app.get("/dashboard/{user_id}", response_class=HTMLResponse)
async def dashboard(user_id: int, request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден.")

    latest_log = (
        db.query(Log)
        .filter(Log.user_id == user.id, Log.status.like("success%"))
        .order_by(Log.login_time.desc())
        .first()
    )
    return templates.TemplateResponse(request, "dashboard.html", {"user": user, "latest_log": latest_log})


@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request, created: int = 0, db: Session = Depends(get_db)) -> HTMLResponse:
    users = db.query(User).order_by(User.created_at.desc()).all()
    logs = db.query(Log).order_by(Log.login_time.desc()).limit(100).all()
    return templates.TemplateResponse(
        request,
        "admin.html",
        {"users": users, "logs": logs, "created": bool(created), "roles": sorted(ALLOWED_ROLES)},
    )


@app.post("/admin/users")
async def create_identity_user(
    fullname: str = Form(...),
    role: str = Form(...),
    passport_series: str = Form(...),
    login: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    fullname = fullname.strip()
    passport_series = passport_series.strip().upper()
    login = login.strip()

    if not fullname or not passport_series or not login or not password:
        raise HTTPException(status_code=400, detail="Заполните все поля учетной записи.")
    if role not in ALLOWED_ROLES:
        raise HTTPException(status_code=400, detail="Некорректная роль пользователя.")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Пароль должен быть не короче 6 символов.")

    user = User(
        fullname=fullname,
        role=role,
        passport_series=passport_series,
        login=login,
        password_hash=auth.hash_password(password),
        photo_path="",
        encoding_path="",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Серия паспорта или логин уже существуют.") from exc
    return RedirectResponse(url="/admin?created=1", status_code=303)


@app.post("/admin/users/{user_id}/delete")
async def delete_user(user_id: int, db: Session = Depends(get_db)) -> RedirectResponse:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден.")

    remove_file(user.face_template_path)
    remove_file(user.photo_path)
    remove_file(user.encoding_path)
    db.delete(user)
    db.commit()
    return RedirectResponse(url="/admin", status_code=303)


def _require_credential_user(db: Session, passport_series: str, login: str, password: str) -> User:
    if not passport_series or not login or not password:
        raise HTTPException(status_code=400, detail="Введите серию паспорта, логин и пароль.")

    user = auth.find_user_by_credentials(db, passport_series, login)
    if user is None or not auth.verify_password(password, user.password_hash):
        db.add(Log(status="denied bad_credentials"))
        db.commit()
        raise HTTPException(status_code=401, detail="Неверные паспортные данные, логин или пароль.")
    return user
