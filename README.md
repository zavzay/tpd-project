# Рецепты AI — Backend

## Запуск

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m app.seed               # загрузка тестовых данных
uvicorn app.main:app --reload
API: http://localhost:8000/api/v1
Swagger: http://localhost:8000/docs
