import sqlite3

# Старые названия рецептов, которые надо удалить (чтобы залить исправленную версию)
OLD_TITLES = [
    "Салат Оливье",
    "Борщ",
    "Паста Карбонара",
    "Греческий салат",
    "Шакшука",
]

conn = sqlite3.connect('app.db')
c = conn.cursor()

# Удаляем сами рецепты
placeholders = ",".join("?" * len(OLD_TITLES))
c.execute(f"DELETE FROM recipe_ingredients WHERE recipe_id IN (SELECT id FROM recipes WHERE title IN ({placeholders}))", OLD_TITLES)
c.execute(f"DELETE FROM saved_recipes WHERE recipe_id IN (SELECT id FROM recipes WHERE title IN ({placeholders}))", OLD_TITLES)
c.execute(f"DELETE FROM reviews WHERE recipe_id IN (SELECT id FROM recipes WHERE title IN ({placeholders}))", OLD_TITLES)
c.execute(f"DELETE FROM recipes WHERE title IN ({placeholders})", OLD_TITLES)

conn.commit()
print(f"Удалено рецептов: {c.rowcount if c.rowcount >= 0 else '?'}")
conn.close()