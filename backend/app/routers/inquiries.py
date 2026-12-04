from fastapi import Depends, Request
from app.routers.auth import require_admin
from typing import List
from fastapi import APIRouter, HTTPException
from app.models import InquiryCreate, InquiryOut, InquiryReplyUpdate
from app.services import inquiry_service

router = APIRouter(prefix="/api/inquiries", tags=["inquiries"])


@router.get("", response_model=List[InquiryOut])
def get_inquiries(request: Request):
    admin = (request.session.get("user") or {}).get("role") == "admin"
    return inquiry_service.list_inquiries(None if admin else request.session.get("owner", ""))


@router.post("", response_model=InquiryOut, status_code=201)
def post_inquiry(payload: InquiryCreate, request: Request):
    import secrets
    owner = request.session.setdefault("owner", secrets.token_hex(24))
    try:
        return inquiry_service.create_inquiry(dict(payload.model_dump(), owner_key=owner))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/{inquiry_id}", dependencies=[Depends(require_admin)], response_model=InquiryOut)
def patch_inquiry(inquiry_id: int, payload: InquiryReplyUpdate):
    updated = inquiry_service.reply_inquiry(
        inquiry_id=inquiry_id,
        status=payload.status,
        admin_reply=payload.admin_reply,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="找不到該筆詢價單")
    return updated
