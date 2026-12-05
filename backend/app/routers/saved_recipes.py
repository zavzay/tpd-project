from fastapi import APIRouter, Depends, Query, status, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.errors import APIError
from app.models import Allergen, Recipe, SavedRecipe, User
from app.schemas import (
    SavedRecipeListItem, SavedRecipeListResponse, SavedRecipeResponse,
    SaveRecipeRequest,
)
from app.services.adaptation import adapt_recipe

router = APIRouter(prefix="/saved-recipes", tags=["saved-recipes"])


def _to_response(saved: SavedRecipe) -> SavedRecipeResponse:
    return SavedRecipeResponse(
        id=saved.id,
        recipeId=saved.recipe_id,
        title=saved.title,
        targetServings=saved.target_servings,
        selectedAllergens=saved.selected_allergens or [],
        adaptation=saved.adaptation,
        createdAt=saved.created_at,
    )


def _validate_allergens(db: Session, allergens: list[str]) -> None:
    if not allergens:
        return
    known = {a.code for a in db.query(Allergen).all()}
    unknown = [c for c in allergens if c not in known]
    if unknown:
        raise APIError(
            422,
            "VALIDATION_ERROR",
            f"Неизвестный код аллергена: {unknown[0]}",
            {"field": "allergens", "unknownValues": unknown},
        )


@router.post("", response_model=SavedRecipeResponse)
def save_recipe(
    payload: SaveRecipeRequest,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.get(Recipe, payload.recipeId)
    if not recipe:
        raise APIError(404, "RECIPE_NOT_FOUND", "Рецепт не найден")
    
    _validate_allergens(db, payload.allergens)

    # Ищем существующие сохранения этого рецепта у пользователя
    existing_saved = db.query(SavedRecipe).filter(
        SavedRecipe.user_id == user.id,
        SavedRecipe.recipe_id == recipe.id
    ).all()

    # Проверяем, нет ли уже точно такой же версии (порции + аллергены)
    for s in existing_saved:
        # Сравниваем множества, чтобы порядок аллергенов не имел значения
        if s.target_servings == payload.servings and set(s.selected_allergens or []) == set(payload.allergens or []):
            # Если дубликат найден — просто возвращаем существующий (статус 200)
            response.status_code = status.HTTP_200_OK
            return _to_response(s)

    # Если дубликата нет, создаем новую запись (статус 201)
    adaptation = adapt_recipe(db, recipe, payload.servings, payload.allergens)
    title = payload.title or f"{recipe.title} — {payload.servings} порций"
    saved = SavedRecipe(
        user_id=user.id,
        recipe_id=recipe.id,
        title=title,
        target_servings=payload.servings,
        selected_allergens=payload.allergens,
        adaptation=adaptation,
    )
    db.add(saved)
    db.commit()
    db.refresh(saved)
    
    response.status_code = status.HTTP_201_CREATED
    return _to_response(saved)


@router.get("", response_model=SavedRecipeListResponse)
def list_saved(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(SavedRecipe).filter(SavedRecipe.user_id == user.id)
    total = q.count()
    rows = (
        q.order_by(SavedRecipe.created_at.desc(), SavedRecipe.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    items = [
        SavedRecipeListItem(
            id=r.id,
            recipeId=r.recipe_id,
            title=r.title,
            targetServings=r.target_servings,
            selectedAllergens=r.selected_allergens or [],
            createdAt=r.created_at,
        )
        for r in rows
    ]
    return SavedRecipeListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{saved_id}", response_model=SavedRecipeResponse)
def get_saved(
    saved_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved = db.get(SavedRecipe, saved_id)
    if not saved or saved.user_id != user.id:
        raise APIError(404, "SAVED_RECIPE_NOT_FOUND", "Сохранённый рецепт не найден")
    return _to_response(saved)


@router.delete("/{saved_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_saved(
    saved_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved = db.get(SavedRecipe, saved_id)
    if not saved or saved.user_id != user.id:
        raise APIError(404, "SAVED_RECIPE_NOT_FOUND", "Сохранённый рецепт не найден")
    db.delete(saved)
    db.commit()