import json
from app.database import SessionLocal, engine, Base
from app.models import Allergen, Ingredient, Recipe, RecipeIngredient


# Полный список аллергенов (соответствует seed.py)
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


def diagnostic(db):
    print("=== ДИАГНОСТИКА ===")
    allergens_count = db.query(Allergen).count()
    ingredients_count = db.query(Ingredient).count()
    ing_with_allergens = db.query(Ingredient).filter(Ingredient.allergens.any()).count()
    recipes_count = db.query(Recipe).count()
    links_count = db.query(RecipeIngredient).count()

    print(f"Аллергенов в БД: {allergens_count}")
    print(f"Ингредиентов в БД: {ingredients_count}")
    print(f"Из них с аллергенами: {ing_with_allergens}")
    print(f"Рецептов в БД: {recipes_count}")
    print(f"Связей рецепт-ингредиент: {links_count}")
    print()

    sample = db.query(Ingredient).filter(Ingredient.allergens.any()).limit(5).all()
    if sample:
        print("Примеры ингредиентов С аллергенами:")
        for ing in sample:
            print(f"  {ing.name}: {[a.code for a in ing.allergens]}")
    else:
        print("!!! Ни у одного ингредиента нет аллергенов")
    print()


def ensure_allergens(db):
    print("=== СОЗДАНИЕ АЛЛЕРГЕНОВ ===")
    added = 0
    for code, name, desc in ALLERGENS:
        if not db.query(Allergen).filter(Allergen.code == code).first():
            db.add(Allergen(code=code, name=name, description=desc))
            print(f"  + {code} ({name})")
            added += 1
    db.commit()
    print(f"Добавлено аллергенов: {added}\n")


def attach_allergens_from_json(db, json_path="recipes_seed.json"):
    print("=== ПРИВЯЗКА АЛЛЕРГЕНОВ К ИНГРЕДИЕНТАМ ===")
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            recipes_data = json.load(f)
    except FileNotFoundError:
        print(f"  ! {json_path} не найден\n")
        return

    # Собираем уникальные (название ингредиента → коды аллергенов)
    ingredient_allergens = {}
    for r_data in recipes_data:
        for ing_data in r_data.get("ingredients", []):
            name = ing_data["name"]
            codes = ing_data.get("allergens", [])
            ingredient_allergens.setdefault(name, set()).update(codes)

    print(f"Уникальных ингредиентов в JSON: {len(ingredient_allergens)}")

    fixed = 0
    for ing_name, allergen_codes in ingredient_allergens.items():
        if not allergen_codes:
            continue
        ing = db.query(Ingredient).filter(Ingredient.name == ing_name).first()
        if not ing:
            print(f"  ! '{ing_name}' нет в БД, пропускаем")
            continue

        current = {a.code for a in ing.allergens}
        added = []
        for code in allergen_codes:
            if code not in current:
                allergen = db.query(Allergen).filter(Allergen.code == code).first()
                if allergen:
                    ing.allergens.append(allergen)
                    added.append(code)

        if added:
            print(f"  + {ing_name}: {added}")
            fixed += 1

    db.commit()
    print(f"Обновлено ингредиентов: {fixed}\n")


def verify(db):
    print("=== ПРОВЕРКА ПО РЕЦЕПТАМ ===")
    try:
        with open("recipes_seed.json", "r", encoding="utf-8") as f:
            recipes_data = json.load(f)
    except FileNotFoundError:
        return

    for r_data in recipes_data:
        title = r_data["title"]
        recipe = db.query(Recipe).filter(Recipe.title == title).first()
        if not recipe:
            print(f"  ? '{title}' нет в БД")
            continue

        codes = set()
        for ri in recipe.recipe_ingredients:
            for a in ri.ingredient.allergens:
                codes.add(a.code)

        if codes:
            print(f"  ✓ {title}: {sorted(codes)}")
        else:
            print(f"  ✗ {title}: ПУСТО")


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        diagnostic(db)
        ensure_allergens(db)
        attach_allergens_from_json(db)
        verify(db)
    finally:
        db.close()
    print("\nГотово! Перезапустите бэкенд (Ctrl+C → uvicorn app.main:app --reload) и обновите страницу.")