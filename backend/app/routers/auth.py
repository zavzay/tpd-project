import uuid
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, status, UploadFile, File
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.errors import APIError
from app.models import User
from app.schemas import (
    AuthResponse, LoginRequest, RegisterRequest, UserResponse, UserUpdateRequest
)
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _user_to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        displayName=user.display_name,
        avatarUrl=user.avatar_url,
        isAdmin=user.is_admin,
        nickname=user.nickname,
        createdAt=user.created_at,
    )


def _auth_response(user: User) -> AuthResponse:
    return AuthResponse(
        accessToken=create_access_token(user.id),
        tokenType="Bearer",
        expiresIn=settings.ACCESS_TOKEN_EXPIRE_SECONDS,
        # .model_dump() нужен, чтобы Pydantic не выдавал ошибку при вложении объекта в объект
        user=_user_to_response(user).model_dump(),
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise APIError(409, "CONFLICT", "Email уже зарегистрирован")
    
    # Проверка уникальности никнейма
    if payload.nickname:
        existing_nick = db.query(User).filter(User.nickname == payload.nickname).first()
        if existing_nick:
            raise APIError(409, "CONFLICT", "Этот никнейм уже занят")

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        display_name=payload.displayName,
        nickname=payload.nickname  # <-- ДОБАВИТЬ СОХРАНЕНИЕ
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _auth_response(user)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise APIError(401, "UNAUTHORIZED", "Неверные email или пароль")
    return _auth_response(user)


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return _user_to_response(user)


@router.put("/me", response_model=UserResponse)
def update_me(
    payload: UserUpdateRequest, 
    user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if payload.displayName is not None:
        user.display_name = payload.displayName

    if payload.avatarUrl is not None:
        user.avatar_url = payload.avatarUrl

    if payload.nickname is not None:
        # Проверяем, не занят ли никнейм другим пользователем
        existing_nick = db.query(User).filter(User.nickname == payload.nickname, User.id != user.id).first()
        if existing_nick:
            raise APIError(409, "CONFLICT", "Этот никнейм уже занят")
        user.nickname = payload.nickname

    if payload.email and payload.email != user.email:
        # Проверяем, не занят ли email другим пользователем
        existing_email = db.query(User).filter(User.email == payload.email).first()
        if existing_email:
            raise APIError(409, "CONFLICT", "Email уже занят")
        user.email = payload.email
    
    db.commit()
    db.refresh(user)
    return _user_to_response(user)


@router.post("/me/avatar", response_model=UserResponse)
async def upload_avatar(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Проверяем, что переданный файл — картинка
    if not file.content_type.startswith("image/"):
        raise APIError(400, "BAD_REQUEST", "Файл должен быть изображением (jpeg, png и т.д.)")
    
    # Генерируем уникальное имя файла
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"user_{user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    
    # Путь к папке static/avatars (на 3 уровня вверх от routers -> app -> backend -> static)
    avatar_dir = Path(__file__).resolve().parent.parent.parent / "static" / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    file_path = avatar_dir / filename
    
    # Сохраняем файл
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Обновляем путь в БД (с ведущим слешем, чтобы FastAPI корректно раздавал его)
    user.avatar_url = f"/static/avatars/{filename}"
    db.commit()
    db.refresh(user)
    
    return _user_to_response(user)