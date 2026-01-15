from pydantic import BaseModel, Field
from typing import Optional

class AdvertisementCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: int = Field(..., gt=0)

class AdvertisementUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[int] = Field(None, gt=0)

class AdvertisementResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    price: int
    user_id: int

    class Config:
        orm_mode = True