from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, Recipe, Review, SavedRecipe
from app.schemas import PublicProfileResponse, RecipeListItem

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{nickname}", response_model=PublicProfileResponse)
def get_profile(nickname: str, db: Session = Depends(get_db)):
    # Ищем пользователя по никнейму
    user = db.query(User).filter(User.nickname == nickname).first()
    if not user:
        raise HTTPException(status_code=404, detail="Профиль не найден")
        
    # Ищем все рецепты этого автора
    recipes = db.query(Recipe).filter(Recipe.author_id == user.id).all()
    
    recipes_list = []
    for r in recipes:
        # Считаем статистику
        avg_rating = db.query(func.avg(Review.rating)).filter(Review.recipe_id == r.id).scalar() or 0.0
        likes = db.query(SavedRecipe).filter(SavedRecipe.recipe_id == r.id).count()
        
        recipes_list.append(RecipeListItem(
            id=r.id, 
            title=r.title, 
            description=r.description, 
            baseServings=r.base_servings,
            imageUrl=r.image_url, 
            avgRating=round(float(avg_rating), 1), 
            views=r.views or 0,
            likes=likes, 
            authorName=user.display_name, 
            authorNickname=user.nickname
        ))

    return PublicProfileResponse(
        email=user.email, 
        displayName=user.display_name,
        avatarUrl=user.avatar_url, 
        nickname=user.nickname,
        recipes=recipes_list
    )