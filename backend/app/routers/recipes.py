from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import APIError
from app.models import Allergen, Recipe
from app.schemas import (
    AdaptRequest, AdaptResponse, RecipeDetail, RecipeIngredientResponse,
    RecipeListItem, RecipeListResponse,
)
from app.services.adaptation import adapt_recipe

router = APIRouter(prefix="/recipes", tags=["recipes"])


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
    items = [
        RecipeListItem(
            id=r.id,
            title=r.title,
            description=r.description,
            baseServings=r.base_servings,
            imageUrl=r.image_url,
        )
        for r in rows
    ]
    return RecipeListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{recipe_id}", response_model=RecipeDetail)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise APIError(404, "RECIPE_NOT_FOUND", "Рецепт не найден")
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
    return RecipeDetail(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        baseServings=recipe.base_servings,
        imageUrl=recipe.image_url,
        ingredients=ingredients,
        steps=recipe.steps or [],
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
                422,
                "VALIDATION_ERROR",
                f"Неизвестный код аллергена: {unknown[0]}",
                {"field": "allergens", "unknownValues": unknown},
            )
    return adapt_recipe(db, recipe, payload.servings, payload.allergens)