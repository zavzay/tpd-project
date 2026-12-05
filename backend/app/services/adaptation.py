from sqlalchemy.orm import Session

from app.models import Recipe, Substitution


DISCLAIMER = (
    "Информация об аллергенах и заменах носит справочный характер "
    "и не заменяет консультацию врача. Проверяйте состав продуктов самостоятельно."
)

# Встроенный справочник: (название ингредиента, код аллергена) -> (замена, ratio, объяснение)
FALLBACK_SUBSTITUTIONS = {
    # --- Яйца ---
    ("Яйца куриные", "eggs"): (
        "Семена льна (молотые)", 1.0,
        "1 ст.л. молотых семян льна + 3 ст.л. воды = 1 яйцо. Для выпечки связующая способность отличная.",
    ),
    ("Майонез", "eggs"): (
        "Растительный майонез без яиц", 1.0,
        "Веганский майонез на растительных маслах. Вкус почти идентичен классическому.",
    ),
    # --- Глютен ---
    ("Мука пшеничная", "gluten"): (
        "Мука рисовая (или безглютеновая смесь)", 1.0,
        "Для выпечки добавьте 0.5 ч.л. ксантановой камеди на 200 г муки — иначе тесто рассыпется.",
    ),
    ("Спагетти", "gluten"): (
        "Паста из рисовой или кукурузной муки", 1.0,
        "Готовится быстрее обычной. Следите, чтобы не разварилась.",
    ),
    ("Лапша яичная", "gluten"): (
        "Рисовая лапша", 1.0,
        "Часто не требует варки — достаточно залить кипятком на 3–5 минут.",
    ),
    ("Хлеб", "gluten"): (
        "Хлеб безглютеновый", 1.0,
        "Берите сертифицированный безглютеновый хлеб. Структура плотнее обычного.",
    ),
    ("Хлеб белый", "gluten"): (
        "Хлеб безглютеновый", 1.0,
        "Берите сертифицированный безглютеновый хлеб.",
    ),
    ("Печенье Савоярди", "gluten"): (
        "Безглютеновое печенье", 1.0,
        "Пропитывается быстрее обычного — не держите в кофе долго.",
    ),
    # --- Лактоза ---
    ("Молоко", "lactose"): (
        "Растительное молоко (овсяное, миндальное)", 1.0,
        "Овсяное самое нейтральное по вкусу. Миндальное добавит лёгкий ореховый акцент.",
    ),
    ("Сливки 20%", "lactose"): (
        "Кокосовые сливки", 1.0,
        "Берите верхний слой из банки — он гуще. Даст лёгкий кокосовый привкус.",
    ),
    ("Сметана", "lactose"): (
        "Соевый йогурт", 1.0,
        "Подходит для заправки супов и салатов. Для выпечки не годится — расслоится.",
    ),
    ("Сыр Пармезан", "lactose"): (
        "Дрожжевые хлопья (nutritional yeast)", 1.0,
        "Дают сырный вкус. Не плавятся, но как посыпка работают отлично.",
    ),
    ("Сыр Фета", "lactose"): (
        "Тофу, маринованный в масле с орегано", 1.0,
        "Маринуйте 2+ часа. Плотная текстура, но вкус другой.",
    ),
    ("Моцарелла", "lactose"): (
        "Безлактозный сыр (аналог)", 1.0,
        "Плавятся хуже обычной моцареллы. Берите с высоким содержанием жира.",
    ),
    ("Масло сливочное", "lactose"): (
        "Кокосовое масло или оливковое", 1.0,
        "Кокосовое для выпечки (лёгкий сладковатый привкус), оливковое — для жарки.",
    ),
    ("Творог", "lactose"): (
        "Тофу, размятый вилкой", 1.0,
        "Для сладких сырников добавьте сахар и ваниль — иначе будет пресно.",
    ),
    # --- Орехи ---
    ("Грецкие орехи", "nuts"): (
        "Семечки подсолнечника", 1.0,
        "Сохраняют хруст, но блюдо станет менее ароматным.",
    ),
    ("Орехи", "nuts"): (
        "Семечки подсолнечника", 1.0,
        "Подсушите на сухой сковороде — вернётся хрусткость.",
    ),
    # --- Арахис ---
    ("Арахис", "peanuts"): (
        "Семечки подсолнечника", 1.0,
        "Текстура похожа, но вкус другой. В соусах можно добавить щепотку соли.",
    ),
    # --- Соя ---
    ("Тофу", "soy"): (
        "Куриное филе", 1.0,
        "Не вегетарианский вариант. Если соя — единственный аллерген, курица подойдёт.",
    ),
    ("Соус соевый", "soy"): (
        "Кокосовые аминокислоты", 1.0,
        "Похожий вкус умами, без сои. Чуть слаще обычного соевого.",
    ),
    ("Колбаса варёная", "soy"): (
        "Колбаса без соевого белка", 1.0,
        "Ищите на упаковке пометку «без сои». Обычно дороже обычной.",
    ),
    # --- Рыба ---
    ("Соус рыбный", "fish"): (
        "Соевый соус + сок лайма", 1.0,
        "2 ст.л. соевого + 1 ч.л. сока лайма = 1 ст.л. рыбного.",
    ),
    ("Соус Цезарь", "fish"): (
        "Веганский соус Цезарь", 1.0,
        "Анчоусы заменены каперсами/нори. Вкус отличается, но общий профиль сохранён.",
    ),
    # --- Моллюски ---
    ("Креветки", "shellfish"): (
        "Куриное филе", 1.0,
        "Нарежьте кубиками и обжарьте с чесноком. Морского вкуса не будет.",
    ),
}


def _original_snapshot(ingredient, ri, amount, codes):
    return {
        "ingredientId": ingredient.id,
        "name": ingredient.name,
        "amount": amount,
        "unit": ri.unit,
        "allergens": codes,
    }


def adapt_recipe(
    db: Session,
    recipe: Recipe,
    target_servings: int,
    selected_allergens: list[str],
) -> dict:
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
            # 1. Поиск в БД
            sub = (
                db.query(Substitution)
                .filter(Substitution.original_ingredient_id == ing.id)
                .order_by(Substitution.id.asc())
                .first()
            )

            if sub is not None:
                # Применяем замену из БД
                entry["name"] = sub.replacement_name
                entry["amount"] = scaled_amount * sub.ratio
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
                entry["original"] = _original_snapshot(ing, ri, scaled_amount, allergen_codes)

            else:
                # 2. Поиск в встроенном справочнике
                fallback = None
                for code in triggered:
                    fallback = FALLBACK_SUBSTITUTIONS.get((ing.name, code))
                    if fallback:
                        break

                if fallback:
                    replacement_name, ratio, explanation = fallback
                    entry["name"] = replacement_name
                    entry["amount"] = scaled_amount * ratio
                    entry["allergens"] = []
                    entry["substitutionStatus"] = "applied"
                    entry["substitution"] = {
                        "replacementName": replacement_name,
                        "ratio": ratio,
                        "tasteExplanation": explanation,
                        "warnings": [],
                        "flag": "recommended",
                        "restrictions": [],
                        "sourceUrl": None,
                        "sourceTitle": "Встроенный справочник замен",
                    }
                    entry["original"] = _original_snapshot(ing, ri, scaled_amount, allergen_codes)

                else:
                    # 3. Не нашли — оставляем как есть, но помечаем
                    entry["substitutionStatus"] = "notFound"
                    warnings.append(
                        f"Для ингредиента «{ing.name}» не найдена безопасная замена. "
                        f"Рекомендуем исключить его или проконсультироваться со специалистом."
                    )

        # ВСЕГДА добавляем ингредиент в результат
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