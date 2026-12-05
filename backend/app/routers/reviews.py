from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Review, User, Recipe
from app.schemas import ReviewCreate, ReviewResponse
from app.errors import APIError

router = APIRouter(prefix="/recipes/{recipe_id}/reviews", tags=["reviews"])


def _review_to_response(r: Review) -> ReviewResponse:
    return ReviewResponse(
        id=r.id,
        userId=r.user_id,
        userName=r.user.display_name or "Пользователь",
        userNickname=r.user.nickname,   # <-- Передаем никнейм для ссылки
        userAvatar=r.user.avatar_url,
        rating=r.rating,
        text=r.text,
        createdAt=r.created_at,
    )


@router.get("", response_model=List[ReviewResponse])
def get_reviews(recipe_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.query(Review)
        .filter(Review.recipe_id == recipe_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    return [_review_to_response(r) for r in reviews]


@router.post("", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
    recipe_id: int,
    payload: ReviewCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise APIError(404, "NOT_FOUND", "Рецепт не найден")

    review = Review(
        user_id=user.id,
        recipe_id=recipe_id,
        rating=payload.rating,
        text=payload.text,
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    return _review_to_response(review)