from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CafeBase(BaseModel):
    """카페 기본 스키마"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    url: Optional[str] = None
    category: Optional[str] = None
    is_active: bool = True
    total_members: int = 0
    daily_visitors: int = 0


class CafeCreate(CafeBase):
    """카페 생성 스키마"""
    pass


class CafeUpdate(BaseModel):
    """카페 업데이트 스키마"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    url: Optional[str] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None
    total_members: Optional[int] = None
    daily_visitors: Optional[int] = None


class CafeResponse(CafeBase):
    """카페 응답 스키마"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
