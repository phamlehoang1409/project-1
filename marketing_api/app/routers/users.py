from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.user import UserOut
from app.models.user import User
from app.dependencies.auth import get_current_user, require_admin
from app.services.user_service import get_users

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserOut, summary="Lấy thông tin tài khoản hiện tại")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("", response_model=List[UserOut], summary="Danh sách người dùng (Admin)")
def list_users(
    search: Optional[str] = Query(None, description="Tìm theo tên hoặc email"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    return get_users(db, search)
