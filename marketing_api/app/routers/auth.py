from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.auth import UserRegister, UserLogin, RegisterResponse, LoginResponse, RefreshTokenRequest
from app.services.auth_service import register_user, authenticate_user, refresh_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED, summary="Đăng ký tài khoản")
def register(data: UserRegister, db: Session = Depends(get_db)):
    return register_user(db, data)

@router.post("/login", response_model=LoginResponse, summary="Đăng nhập hệ thống")
def login(data: UserLogin, db: Session = Depends(get_db)):
    return authenticate_user(db, data)

@router.post("/refresh", summary="Cấp lại Access Token")
def refresh(data: RefreshTokenRequest, db: Session = Depends(get_db)):
    return refresh_access_token(db, data.refresh_token)
