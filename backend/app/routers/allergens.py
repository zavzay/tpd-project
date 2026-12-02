from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Allergen
from app.schemas import AllergenResponse

router = APIRouter(prefix="/allergens", tags=["allergens"])


@router.get("", response_model=List[AllergenResponse])
def list_allergens(db: Session = Depends(get_db)):
    rows = db.query(Allergen).order_by(Allergen.code.asc()).all()
    return [
        AllergenResponse(code=r.code, name=r.name, description=r.description)
        for r in rows
    ]