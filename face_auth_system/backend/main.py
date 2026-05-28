from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from database import SessionLocal, create_database
from models.activity_log import ActivityLog
from routes.admin import router as admin_router
from routes.auth import router as auth_router
from routes.users import router as users_router
from seed import seed_users


settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(admin_router)


@app.middleware("http")
async def request_audit_log(request: Request, call_next):
    response = await call_next(request)
    if request.url.path != "/health":
        with SessionLocal() as db:
            db.add(
                ActivityLog(
                    action="http_request",
                    detail=f"{request.method} {request.url.path} -> {response.status_code}",
                    ip_address=request.client.host if request.client else None,
                )
            )
            db.commit()
    return response


@app.on_event("startup")
def startup() -> None:
    create_database()
    with SessionLocal() as db:
        seed_users(db)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
