from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, Table, DateTime, Text, JSON, Boolean
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


ingredient_allergen = Table(
    "ingredient_allergens",
    Base.metadata,
    Column("ingredient_id", Integer, ForeignKey("ingredients.id"), primary_key=True),
    Column("allergen_code", String, ForeignKey("allergens.code"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    display_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    avatar_url = Column(String, nullable=True)
    nickname = Column(String, unique=True, nullable=True)
    recipes = relationship("Recipe", back_populates="author")
    saved_recipes = relationship("SavedRecipe", back_populates="user", cascade="all, delete-orphan")


class Allergen(Base):
    __tablename__ = "allergens"
    code = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)


class Ingredient(Base):
    __tablename__ = "ingredients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    allergens = relationship("Allergen", secondary=ingredient_allergen, lazy="selectin")


class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    base_servings = Column(Integer, nullable=False)
    image_url = Column(String, nullable=True)
    steps = Column(JSON, default=list, nullable=False)
    views = Column(Integer, default=0)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    author = relationship("User", back_populates="recipes")

    recipe_ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    recipe_id = Column(Integer, ForeignKey("recipes.id"), primary_key=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), primary_key=True)
    amount = Column(Float, nullable=False)
    unit = Column(String, nullable=False)  # g | ml | pcs

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", lazy="joined")


class Substitution(Base):
    __tablename__ = "substitutions"
    id = Column(Integer, primary_key=True)
    original_ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False)
    replacement_name = Column(String, nullable=False)
    ratio = Column(Float, default=1.0, nullable=False)
    taste_explanation = Column(Text, nullable=False)
    warnings = Column(JSON, default=list, nullable=False)
    flag = Column(String, default="recommended", nullable=False)
    restrictions = Column(JSON, default=list, nullable=False)
    source_url = Column(String, nullable=True)
    source_title = Column(String, nullable=True)

    original_ingredient = relationship("Ingredient")


class SavedRecipe(Base):
    __tablename__ = "saved_recipes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False)
    title = Column(String, nullable=False)
    target_servings = Column(Integer, nullable=False)
    selected_allergens = Column(JSON, default=list, nullable=False)
    adaptation = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_recipes")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False)
    rating = Column(Integer, nullable=False) # Например, от 1 до 5
    text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User")
    recipe = relationship("Recipe")

