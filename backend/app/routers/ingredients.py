from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import APIError
from app.models import Ingredient, Substitution

router = APIRouter(prefix="/ingredients", tags=["ingredients"])


@router.get("/{ingredient_id}/substitution")
def get_substitution(ingredient_id: int, db: Session = Depends(get_db)):
    ing = db.get(Ingredient, ingredient_id)
    if not ing:
        raise APIError(404, "NOT_FOUND", "Ингредиент не найден")
    sub = (
        db.query(Substitution)
        .filter(Substitution.original_ingredient_id == ingredient_id)
        .order_by(Substitution.id.asc())
        .first()
    )
    if not sub:
        return {"ingredientId": ingredient_id, "substitution": None}
    return {
        "ingredientId": ingredient_id,
        "substitution": {
            "replacementName": sub.replacement_name,
            "ratio": sub.ratio,
            "tasteExplanation": sub.taste_explanation,
            "warnings": sub.warnings or [],
            "flag": sub.flag or "recommended",
            "restrictions": sub.restrictions or [],
            "sourceUrl": sub.source_url,
            "sourceTitle": sub.source_title,
        },
    }