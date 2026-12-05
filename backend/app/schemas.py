from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    displayName: Optional[str] = None
    nickname: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    avatarUrl: Optional[str] = None
    displayName: Optional[str] = None
    createdAt: datetime
    nickname: Optional[str] = None


class AuthResponse(BaseModel):
    accessToken: str
    tokenType: str = "Bearer"
    expiresIn: int
    user: UserResponse

class UserUpdateRequest(BaseModel):
    email: Optional[EmailStr] = None
    displayName: Optional[str] = None
    avatarUrl: Optional[str] = None
    nickname: Optional[str] = None


# --- Allergens ---
class AllergenResponse(BaseModel):
    code: str
    name: str
    description: Optional[str] = None


# --- Recipes ---
class RecipeListItem(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    baseServings: int
    imageUrl: Optional[str] = None
    # --- Статистика ---
    avgRating: float = 0.0
    reviewsCount: int = 0
    views: int = 0
    likes: int = 0
    # --- Автор ---
    authorName: Optional[str] = None
    authorNickname: Optional[str] = None

class RecipeListResponse(BaseModel):
    items: List[RecipeListItem]
    total: int
    limit: int
    offset: int


class RecipeIngredientResponse(BaseModel):
    ingredientId: int
    name: str
    amount: float
    unit: str
    allergens: List[str]


class RecipeDetail(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    baseServings: int
    imageUrl: Optional[str] = None
    # --- Статистика ---
    avgRating: float = 0.0
    reviewsCount: int = 0
    views: int = 0
    likes: int = 0
    # --- Автор ---
    authorName: Optional[str] = None
    authorNickname: Optional[str] = None
    # --- Контент ---
    ingredients: List[RecipeIngredientResponse]
    steps: List[str]


# --- Adapt ---
class AdaptRequest(BaseModel):
    servings: int = Field(ge=1, le=100)
    allergens: List[str] = []


class SubstitutionObject(BaseModel):
    replacementName: str
    ratio: float
    tasteExplanation: str
    warnings: List[str]
    flag: str
    restrictions: List[str]
    sourceUrl: Optional[str] = None
    sourceTitle: Optional[str] = None


class OriginalIngredient(BaseModel):
    ingredientId: int
    name: str
    amount: float
    unit: str
    allergens: List[str]


class AdaptedIngredient(BaseModel):
    ingredientId: int
    name: str
    amount: float
    unit: str
    allergens: List[str]
    substitutionStatus: str  # none | applied | notFound
    substitution: Optional[SubstitutionObject] = None
    original: Optional[OriginalIngredient] = None


class AdaptResponse(BaseModel):
    recipeId: int
    title: str
    baseServings: int
    targetServings: int
    scaleFactor: float
    selectedAllergens: List[str]
    ingredients: List[AdaptedIngredient]
    steps: List[str]
    warnings: List[str]
    disclaimer: str

class PublicProfileResponse(BaseModel):
    email: str
    displayName: Optional[str] = None
    avatarUrl: Optional[str] = None
    nickname: Optional[str] = None
    recipes: List[RecipeListItem] = []

# --- Saved recipes ---
class SaveRecipeRequest(BaseModel):
    recipeId: int
    servings: int = Field(ge=1, le=100)
    allergens: List[str] = []
    title: Optional[str] = None


class SavedRecipeListItem(BaseModel):
    id: int
    recipeId: int
    title: str
    targetServings: int
    selectedAllergens: List[str]
    createdAt: datetime


class SavedRecipeListResponse(BaseModel):
    items: List[SavedRecipeListItem]
    total: int
    limit: int
    offset: int


class SavedRecipeResponse(BaseModel):
    id: int
    recipeId: int
    title: str
    targetServings: int
    selectedAllergens: List[str]
    adaptation: AdaptResponse
    createdAt: datetime


# --- Health ---
class HealthResponse(BaseModel):
    status: str
    version: str


# --- Admin ---
class RecipeCreate(BaseModel):
    title: str
    description: Optional[str] = None
    baseServings: int = Field(ge=1)
    imageUrl: Optional[str] = None
    steps: List[str] = []

class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    text: Optional[str] = None

class ReviewResponse(BaseModel):
    id: int
    userId: int
    userName: Optional[str] = None
    userNickname: Optional[str] = None  # <-- ДОБАВИТЬ
    userAvatar: Optional[str] = None
    rating: int
    text: Optional[str]
    createdAt: datetime