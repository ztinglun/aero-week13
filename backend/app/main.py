from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import DATABASE_URL, get_db_connection, USE_POSTGRES, init_database
from app.routers import auth, inquiries, products

ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT_DIR / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database()
    yield


app = FastAPI(
    title="Aero 產品平台 API",
    version="1.0.0",
    lifespan=lifespan,
)

from starlette.middleware.sessions import SessionMiddleware
import hashlib
import os
import secrets

key = os.getenv("SESSION_SECRET") or (hashlib.sha256(("aero-session-" + DATABASE_URL).encode()).hexdigest() if DATABASE_URL else secrets.token_urlsafe(48))
app.add_middleware(SessionMiddleware, secret_key=key, https_only=bool(os.getenv("VERCEL")), same_site="lax")

app.include_router(products.router)
app.include_router(inquiries.router)
app.include_router(auth.router)


@app.get("/api/health")
def health():
    if USE_POSTGRES:
        with get_db_connection() as conn:
            conn.execute("SELECT 1")
    return {
        "status": "ok",
        "database_mode": "postgresql" if USE_POSTGRES else "memory_fallback",
    }


@app.get("/inquiry.html")
@app.get("/admin.html")
@app.get("/inquiry")
@app.get("/admin")
@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
