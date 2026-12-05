from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import APIError
from app.models import (
    Allergen, Recipe, RecipeIngredient, Review, SavedRecipe, User
)
from app.schemas import (
    AdaptRequest, AdaptResponse, RecipeCreate, RecipeDetail,
    RecipeIngredientResponse, RecipeListItem, RecipeListResponse,
)
from app.services.adaptation import adapt_recipe
from app.dependencies import get_current_admin_user

router = APIRouter(prefix="/recipes", tags=["recipes"])

def _compute_stats(db: Session, recipe: Recipe) -> dict:
    """Считает рейтинг, отзывы, просмотры и лайки для одного рецепта."""
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.recipe_id == recipe.id).scalar() or 0.0
    reviews_count = db.query(Review).filter(Review.recipe_id == recipe.id).count()
    # Лайк = уникальный пользователь, сохранивший рецепт (чтобы не считать варианты)
    likes = db.query(func.count(func.distinct(SavedRecipe.user_id))).filter(SavedRecipe.recipe_id == recipe.id).scalar() or 0
    return {
        "avgRating": round(float(avg_rating), 1),
        "reviewsCount": reviews_count,
        "views": recipe.views or 0,
        "likes": int(likes),
        "authorName": recipe.author.display_name if recipe.author else None,
        "authorNickname": recipe.author.nickname if recipe.author else None,
    }


@router.get("", response_model=RecipeListResponse)
def list_recipes(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Recipe)
    if search:
        needle = f"%{search.strip().lower()}%"
        q = q.filter(func.lower(Recipe.title).like(needle))

    total = q.count()
    rows = q.order_by(Recipe.id.asc()).offset(offset).limit(limit).all()

    items = []
    for r in rows:
        stats = _compute_stats(db, r)
        items.append(RecipeListItem(
            id=r.id,
            title=r.title,
            description=r.description,
            baseServings=r.base_servings,
            imageUrl=r.image_url,
            **stats,
        ))

    return RecipeListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{recipe_id}", response_model=RecipeDetail)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise APIError(404, "RECIPE_NOT_FOUND", "Рецепт не найден")

    # Увеличиваем счётчик просмотров
    recipe.views = (recipe.views or 0) + 1
    db.commit()
    db.refresh(recipe)

    ingredients = [
        RecipeIngredientResponse(
            ingredientId=ri.ingredient.id,
            name=ri.ingredient.name,
            amount=ri.amount,
            unit=ri.unit,
            allergens=[a.code for a in ri.ingredient.allergens],
        )
        for ri in recipe.recipe_ingredients
    ]

    stats = _compute_stats(db, recipe)

    return RecipeDetail(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        baseServings=recipe.base_servings,
        imageUrl=recipe.image_url,
        ingredients=ingredients,
        steps=recipe.steps or [],
        **stats,
    )


@router.post("/{recipe_id}/adapt", response_model=AdaptResponse)
def adapt(recipe_id: int, payload: AdaptRequest, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise APIError(404, "RECIPE_NOT_FOUND", "Рецепт не найден")
    if payload.allergens:
        known = {a.code for a in db.query(Allergen).all()}
        unknown = [c for c in payload.allergens if c not in known]
        if unknown:
            raise APIError(
                422, "VALIDATION_ERROR",
                f"Неизвестный код аллергена: {unknown[0]}",
                {"field": "allergens", "unknownValues": unknown},
            )
    return adapt_recipe(db, recipe, payload.servings, payload.allergens)


@router.post("", response_model=RecipeDetail, status_code=201)
def create_recipe(
    payload: RecipeCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    new_recipe = Recipe(
        title=payload.title,
        description=payload.description,
        base_servings=payload.baseServings,
        steps=payload.steps,
        image_url=payload.imageUrl,
        author_id=admin.id,
    )
    db.add(new_recipe)
    db.commit()
    db.refresh(new_recipe)

    return RecipeDetail(
        id=new_recipe.id,
        title=new_recipe.title,
        description=new_recipe.description,
        baseServings=new_recipe.base_servings,
        imageUrl=new_recipe.image_url,
        ingredients=[],
        steps=new_recipe.steps or [],
        avgRating=0.0, reviewsCount=0, views=0, likes=0,
        authorName=admin.display_name,
        authorNickname=admin.nickname,
    )

@router.get("/{recipe_id}/similar", response_model=List[RecipeListItem])
def get_similar_recipes(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise APIError(404, "RECIPE_NOT_FOUND", "Рецепт не найден")

    # 1. Ищем рецепты с общими ингредиентами
    ingredient_ids = [ri.ingredient_id for ri in recipe.recipe_ingredients]
    
    similar = db.query(Recipe).join(Recipe.recipe_ingredients).filter(
        RecipeIngredient.ingredient_id.in_(ingredient_ids),
        Recipe.id != recipe_id
    ).group_by(Recipe.id).order_by(func.count(RecipeIngredient.ingredient_id).desc()).limit(3).all()

    # 2. Если нашли меньше 3, добиваем случайными
    if len(similar) < 3:
        excluded_ids = [r.id for r in similar] + [recipe_id]
        more = db.query(Recipe).filter(Recipe.id.notin_(excluded_ids)).order_by(func.random()).limit(3 - len(similar)).all()
        similar.extend(more)

    items = []
    for r in similar:
        stats = _compute_stats(db, r)
        items.append(RecipeListItem(
            id=r.id, title=r.title, description=r.description,
            baseServings=r.base_servings, imageUrl=r.image_url,
            **stats
        ))
    return items