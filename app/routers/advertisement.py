from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.database import SessionLocal
from app.models.advertisement import Advertisement
from app.schemas.advertisement import (
    AdvertisementCreate,
    AdvertisementUpdate,
    AdvertisementResponse
)
from app.auth.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/advertisement")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=AdvertisementResponse)
def create_advertisement(
    data: AdvertisementCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    ad = Advertisement(**data.dict(), user_id=user.id)
    db.add(ad)
    db.commit()
    db.refresh(ad)
    return ad

@router.get("/{advertisement_id}", response_model=AdvertisementResponse)
def get_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).get(advertisement_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Not found")
    return ad

@router.patch("/{advertisement_id}", response_model=AdvertisementResponse)
def update_advertisement(
    advertisement_id: int,
    data: AdvertisementUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    ad = db.query(Advertisement).get(advertisement_id)
    if not ad:
        raise HTTPException(status_code=404)

    if ad.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403)

    for k, v in data.dict(exclude_unset=True).items():
        setattr(ad, k, v)

    db.commit()
    db.refresh(ad)
    return ad

@router.delete("/{advertisement_id}")
def delete_advertisement(
    advertisement_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    ad = db.query(Advertisement).get(advertisement_id)
    if not ad:
        raise HTTPException(status_code=404)

    if ad.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403)

    db.delete(ad)
    db.commit()
    return {"status": "deleted"}

@router.get("")
def search_ads(
    title: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Advertisement)
    if title:
        q = q.filter(Advertisement.title.ilike(f"%{title}%"))
    return q.all()