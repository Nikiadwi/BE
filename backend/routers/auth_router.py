"""
Authentication router.
Handles login, user registration (seed), and current user info.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User, RoleEnum
from schemas import LoginRequest, LoginResponse, UserResponse, MessageResponse
from auth import verify_password, get_password_hash, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, summary="Login pengguna")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login dengan username, password, dan role.
    Mengembalikan JWT access token jika berhasil.
    """
    user = (
        db.query(User)
        .filter(User.username == request.username, User.role == request.role)
        .first()
    )

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username, password, atau role tidak sesuai",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value}
    )

    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse, summary="Info user saat ini")
def get_me(current_user: User = Depends(get_current_user)):
    """Mendapatkan informasi user yang sedang login."""
    return UserResponse.model_validate(current_user)


@router.post(
    "/seed",
    response_model=MessageResponse,
    summary="Buat akun admin default",
)
def seed_admin(db: Session = Depends(get_db)):
    """
    Membuat akun admin default jika belum ada.
    Username: admin, Password: admin123
    """
    existing = db.query(User).filter(User.username == "admin").first()
    if existing:
        return MessageResponse(message="Admin sudah ada", detail="Akun admin sudah dibuat sebelumnya")

    admin = User(
        username="admin",
        password_hash=get_password_hash("admin123"),
        role=RoleEnum.admin,
        nama="Administrator",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)

    return MessageResponse(
        message="Admin berhasil dibuat",
        detail="Username: admin, Password: admin123",
    )
