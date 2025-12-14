from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PlanBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    price: float = Field(..., ge=0)
    duration: int = Field(..., gt=0, description="Duration in days")


class PlanCreate(PlanBase):
    pass


class PlanUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    price: Optional[float] = Field(None, ge=0)
    duration: Optional[int] = Field(None, gt=0)


class PlanPreview(BaseModel):
    id: str
    title: str
    price: float
    trainer_id: str
    trainer_name: str
    duration: int

    class Config:
        from_attributes = True


class PlanResponse(PlanBase):
    id: str
    trainer_id: str
    trainer_name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SubscribeRequest(BaseModel):
    plan_id: str