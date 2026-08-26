from sqlalchemy.orm import Session
from jose import JWTError, jwt
from app.models.user import User
from app.schemas.auth import UserRegister, UserLogin
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.core.exceptions import raise_bad_request, raise_unauthorized

def register_user(db: Session, data: UserRegister) -> dict:
    if db.query(User).filter(User.email == data.email).first():
        raise_bad_request("Email đã tồn tại trên hệ thống")
    
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=data.role.upper() if data.role else "USER",
    )
    db.add(user)
    db.commit()
    return {
        "message": "Đăng ký thành công",
        "email": user.email
    }
def create_default_admin(db: Session):
    admin_email = settings.ADMIN_EMAIL
    admin_password = settings.ADMIN_PASSWORD

    existing_admin = db.query(User).filter(User.email == admin_email).first()

    if existing_admin:
        return

    try:
        admin = User(
            email=admin_email,
            hashed_password=hash_password(admin_password),
            full_name="Administrator",
            role="ADMIN",
            is_active=True
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

    except Exception:
        db.rollback()
        raise
def authenticate_user(db: Session, data: UserLogin) -> dict:
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise_bad_request("Email hoặc mật khẩu không chính xác")
    
    if not user.is_active:
        raise_bad_request("Tài khoản đang bị vô hiệu hóa")

    token_data = {"sub": str(user.id), "email": user.email, "role": user.role}
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)

    return {
        "message": "Đăng nhập thành công",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "email": user.email
    }

def refresh_access_token(db: Session, refresh_token: str) -> dict:
    try:
        payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        token_type: str = payload.get("type")
        user_id: str = payload.get("sub")

        if token_type != "refresh" or user_id is None:
            raise_unauthorized("Refresh token không hợp lệ")
    except JWTError:
        raise_unauthorized("Refresh token đã hết hạn hoặc không hợp lệ")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or not user.is_active:
        raise_unauthorized("Người dùng không tồn tại hoặc đã bị khóa")

    new_access_token = create_access_token(data={"sub": str(user.id), "email": user.email, "role": user.role})
    return {"access_token": new_access_token, "token_type": "bearer"}
