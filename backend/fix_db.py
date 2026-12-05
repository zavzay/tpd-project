import sqlite3

def upgrade_db():
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    
    # Функция для безопасного добавления колонки
    def add_col(table, col, type_):
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {type_}")
            print(f"Добавлена колонка {col} в {table}")
        except sqlite3.OperationalError:
            pass # Уже существует
            
    add_col("users", "is_admin", "BOOLEAN DEFAULT 0")
    add_col("users", "avatar_url", "VARCHAR")
    add_col("users", "nickname", "VARCHAR UNIQUE")
    
    add_col("recipes", "views", "INTEGER DEFAULT 0")
    add_col("recipes", "author_id", "INTEGER REFERENCES users(id)")

    # Делаем вас админом (замените на ваш email!)
    c.execute("UPDATE users SET is_admin = 1 WHERE email = ?", ("a.zavarzin.dev@gmail.com",))
    conn.commit()
    conn.close()
    print("База данных обновлена! Теперь перезайдите в аккаунт.")

if __name__ == "__main__":
    upgrade_db()