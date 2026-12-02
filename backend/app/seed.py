from app.database import Base, SessionLocal, engine
from app.models import (
    Allergen, Ingredient, Recipe, RecipeIngredient, Substitution,
)


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Allergen).count() > 0:
            print("Seed data already present, skipping.")
            return

        allergens = [
            Allergen(code="nuts", name="Орехи", description="Грецкие, миндаль, кешью и др."),
            Allergen(code="peanuts", name="Арахис", description=""),
            Allergen(code="gluten", name="Глютен", description="Пшеница, рожь, ячмень"),
            Allergen(code="lactose", name="Лактоза", description="Молоко и молочные продукты"),
            Allergen(code="eggs", name="Яйца", description=""),
            Allergen(code="soy", name="Соя", description=""),
            Allergen(code="fish", name="Рыба", description=""),
            Allergen(code="shellfish", name="Моллюски", description=""),
            Allergen(code="sesame", name="Кунжут", description=""),
        ]
        db.add_all(allergens)
        db.flush()

        by_code = {a.code: a for a in allergens}

        flour = Ingredient(name="Мука пшеничная", allergens=[by_code["gluten"]])
        butter = Ingredient(name="Масло сливочное", allergens=[by_code["lactose"]])
        eggs = Ingredient(name="Яйца куриные", allergens=[by_code["eggs"]])
        sugar = Ingredient(name="Сахар", allergens=[])
        walnuts = Ingredient(name="Грецкие орехи", allergens=[by_code["nuts"]])
        db.add_all([flour, butter, eggs, sugar, walnuts])
        db.flush()

        db.add(
            Substitution(
                original_ingredient_id=walnuts.id,
                replacement_name="Семечки подсолнечника",
                ratio=1.0,
                taste_explanation=(
                    "Нейтральный вкус, сохраняет хрустящую текстуру, "
                    "но блюдо может стать менее ароматным."
                ),
                warnings=["Может изменить цвет выпечки"],
                flag="recommended",
                restrictions=["Не подходит при аллергии на семечки"],
                source_url="https://example.com/substitutions/nuts",
                source_title="Справочник замен, эксперт-нутрициолог",
            )
        )

        recipe = Recipe(
            title="Шоколадный пирог",
            description="Классический рецепт на 4 порции",
            base_servings=4,
            image_url=None,
            steps=[
                "Разогрейте духовку до 180 °C.",
                "Смешайте сухие ингредиенты.",
                "Добавьте масло и яйца, перемешайте.",
                "Добавьте орехи и выпекайте 40 минут.",
            ],
        )
        db.add(recipe)
        db.flush()

        for ing, amount, unit in [
            (flour, 200.0, "g"),
            (butter, 100.0, "g"),
            (eggs, 2.0, "pcs"),
            (sugar, 150.0, "g"),
            (walnuts, 150.0, "g"),
        ]:
            db.add(
                RecipeIngredient(
                    recipe_id=recipe.id,
                    ingredient_id=ing.id,
                    amount=amount,
                    unit=unit,
                )
            )

        db.commit()
        print("Seed data loaded.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()