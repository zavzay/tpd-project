from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, engine
from app.errors import APIError
from app.routers import allergens, auth, health, ingredients, recipes, saved_recipes, reviews, users 

# Для MVP: создаём таблицы при старте. В продакшене — Alembic.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Рецепты AI API", version="0.1.0")

@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details or {},
            }
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # Приводим ошибки pydantic к сериализуемому виду
    errors = []
    for e in exc.errors():
        errors.append(
            {
                "loc": list(e.get("loc", [])),
                "msg": e.get("msg", ""),
                "type": e.get("type", ""),
            }
        )
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Ошибка валидации запроса",
                "details": {"errors": errors},
            }
        },
    )

# Разрешаем запросы с фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"
app.include_router(health.router, prefix=api_prefix)
app.include_router(auth.router, prefix=api_prefix)
app.include_router(allergens.router, prefix=api_prefix)
app.include_router(recipes.router, prefix=api_prefix)
app.include_router(saved_recipes.router, prefix=api_prefix)
app.include_router(ingredients.router, prefix=api_prefix)
app.include_router(reviews.router, prefix=api_prefix)
app.include_router(users.router, prefix=api_prefix)

from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Путь: от backend/app/main.py поднимаемся на 2 уровня вверх (до tpd-project) и заходим в recipes-ai/dist
DIST = Path(__file__).resolve().parent.parent.parent / "recipes-ai" / "dist"

from fastapi.staticfiles import StaticFiles
from pathlib import Path

# Создаем папку для аватарок, если ее нет
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
(STATIC_DIR / "avatars").mkdir(exist_ok=True)

# Раздаем статику
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file = DIST / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(DIST / "index.html")