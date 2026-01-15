from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.advertisement import Advertisement
from app.schemas.advertisement import (
    AdvertisementCreate,
    AdvertisementUpdate,
    AdvertisementResponse
)

router = APIRouter(prefix="/advertisement")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=AdvertisementResponse)
def create_advertisement(data: AdvertisementCreate, db: Session = Depends(get_db)):
    ad = Advertisement(**data.dict(), user_id=1)
    db.add(ad)
    db.commit()
    db.refresh(ad)
    return ad