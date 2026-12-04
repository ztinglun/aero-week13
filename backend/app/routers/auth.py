from fastapi import APIRouter, HTTPException, Request
from app.models import LoginRequest, UserOut
from app.repositories import user_repo

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=UserOut)
def login(payload: LoginRequest, request: Request):
    user = user_repo.find_user(payload.username.strip(), payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="帳號或密碼錯誤")
    request.session["user"] = user
    return user

@router.get("/me")
def current_user(request: Request):
    return request.session.get("user")

@router.post("/logout")
def logout(request: Request):
    request.session.pop("user", None)
    return {"ok": True}

def require_admin(request: Request):
    if (request.session.get("user") or {}).get("role") != "admin":
        raise HTTPException(403, "請使用管理帳號登入")
