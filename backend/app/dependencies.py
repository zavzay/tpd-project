from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import APIError
from app.models import User
from app.security import decode_token_checked


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise APIError(401, "UNAUTHORIZED", "Требуется токен авторизации")
    token = authorization[len("Bearer "):]
    user_id, err = decode_token_checked(token)
    if err == "TOKEN_EXPIRED":
        raise APIError(401, "TOKEN_EXPIRED", "Срок действия токена истёк")
    if err or user_id is None:
        raise APIError(401, "UNAUTHORIZED", "Невалидный токен")
    user = db.get(User, user_id)
    if not user:
        raise APIError(401, "UNAUTHORIZED", "Пользователь не найден")
    return user

def get_current_admin_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_admin:
        raise APIError(403, "FORBIDDEN", "Требуются права администратора")
    return user