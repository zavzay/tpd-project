from sqlalchemy.orm import Session

from app.models import Recipe, Substitution


DISCLAIMER = (
    "Информация об аллергенах и заменах носит справочный характер "
    "и не заменяет консультацию врача. Проверяйте состав продуктов самостоятельно."
)


def adapt_recipe(
    db: Session,
    recipe: Recipe,
    target_servings: int,
    selected_allergens: list[str],
) -> dict:
    """Возвращает словарь, совместимый со схемой AdaptResponse."""
    scale = target_servings / recipe.base_servings
    ingredients_out: list[dict] = []
    warnings: list[str] = []

    for ri in recipe.recipe_ingredients:
        ing = ri.ingredient
        scaled_amount = ri.amount * scale
        allergen_codes = [a.code for a in ing.allergens]
        triggered = [c for c in allergen_codes if c in selected_allergens]

        entry = {
            "ingredientId": ing.id,
            "name": ing.name,
            "amount": scaled_amount,
            "unit": ri.unit,
            "allergens": allergen_codes,
            "substitutionStatus": "none",
            "substitution": None,
            "original": None,
        }

        if triggered:
            sub = (
                db.query(Substitution)
                .filter(Substitution.original_ingredient_id == ing.id)
                .order_by(Substitution.id.asc())
                .first()
            )
            if sub is not None:
                entry["name"] = sub.replacement_name
                entry["amount"] = scaled_amount * sub.ratio
                # MVP: считаем, что заменитель не содержит аллергенов пользователя.
                # В будущем — искать Ingredient по имени заменителя и брать его аллергены.
                entry["allergens"] = []
                entry["substitutionStatus"] = "applied"
                entry["substitution"] = {
                    "replacementName": sub.replacement_name,
                    "ratio": sub.ratio,
                    "tasteExplanation": sub.taste_explanation,
                    "warnings": sub.warnings or [],
                    "flag": sub.flag or "recommended",
                    "restrictions": sub.restrictions or [],
                    "sourceUrl": sub.source_url,
                    "sourceTitle": sub.source_title,
                }
                entry["original"] = {
                    "ingredientId": ing.id,
                    "name": ing.name,
                    "amount": scaled_amount,
                    "unit": ri.unit,
                    "allergens": allergen_codes,
                }
            else:
                entry["substitutionStatus"] = "notFound"
                warnings.append(
                    f"Для ингредиента «{ing.name}» не найдена безопасная замена. "
                    f"Рекомендуем исключить его или проконсультироваться со специалистом."
                )

        ingredients_out.append(entry)

    return {
        "recipeId": recipe.id,
        "title": recipe.title,
        "baseServings": recipe.base_servings,
        "targetServings": target_servings,
        "scaleFactor": scale,
        "selectedAllergens": selected_allergens,
        "ingredients": ingredients_out,
        "steps": recipe.steps or [],
        "warnings": warnings,
        "disclaimer": DISCLAIMER,
    }