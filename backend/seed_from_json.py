import json
from app.database import SessionLocal, engine, Base
from app.models import Recipe, Ingredient, RecipeIngredient, Allergen, User

# Список аллергенов — на случай, если таблица пустая
ALLERGENS = [
    ("nuts", "Орехи", "Грецкие, миндаль, кешью и др."),
    ("peanuts", "Арахис", ""),
    ("gluten", "Глютен", "Пшеница, рожь, ячмень"),
    ("lactose", "Лактоза", "Молоко и молочные продукты"),
    ("eggs", "Яйца", ""),
    ("soy", "Соя", ""),
    ("fish", "Рыба", ""),
    ("shellfish", "Моллюски", ""),
    ("sesame", "Кунжут", ""),
]


def seed_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 1. Гарантируем, что все аллергены есть
    for code, name, desc in ALLERGENS:
        if not db.query(Allergen).filter(Allergen.code == code).first():
            db.add(Allergen(code=code, name=name, description=desc))
    db.commit()

    admin = db.query(User).filter(User.is_admin == True).first()

    with open("recipes_seed.json", "r", encoding="utf-8") as f:
        recipes_data = json.load(f)

    for r_data in recipes_data:
        if db.query(Recipe).filter(Recipe.title == r_data["title"]).first():
            continue

        recipe = Recipe(
            title=r_data["title"],
            description=r_data["description"],
            base_servings=r_data["baseServings"],
            image_url=r_data["imageUrl"],
            steps=r_data["steps"],
            author_id=admin.id if admin else None,
        )
        db.add(recipe)
        db.flush()

        for ing_data in r_data["ingredients"]:
            ing = db.query(Ingredient).filter(Ingredient.name == ing_data["name"]).first()
            if not ing:
                ing = Ingredient(name=ing_data["name"])
                db.add(ing)
                db.flush()

            # ВСЕГДА прикрепляем аллергены (даже если ингредиент уже существовал)
            current_codes = {a.code for a in ing.allergens}
            for code in ing_data.get("allergens", []):
                if code not in current_codes:
                    allergen = db.query(Allergen).filter(Allergen.code == code).first()
                    if allergen:
                        ing.allergens.append(allergen)

            db.add(RecipeIngredient(
                recipe_id=recipe.id,
                ingredient_id=ing.id,
                amount=ing_data["amount"],
                unit=ing_data["unit"],
            ))

    db.commit()
    print("База рецептов обновлена, аллергены привязаны.")
    db.close()


if __name__ == "__main__":
    seed_db()