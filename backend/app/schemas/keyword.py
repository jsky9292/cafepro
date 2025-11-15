from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.keyword import KeywordType


class KeywordBase(BaseModel):
    """키워드 기본 스키마"""
    keyword: str = Field(..., min_length=1, max_length=200)
    keyword_type: KeywordType = KeywordType.CORE
    search_volume: int = 0
    competition: float = Field(0.0, ge=0.0, le=1.0)
    priority: int = Field(5, ge=1, le=10)
    is_active: bool = True


class KeywordCreate(KeywordBase):
    """키워드 생성 스키마"""
    cafe_id: int


class KeywordUpdate(BaseModel):
    """키워드 업데이트 스키마"""
    keyword: Optional[str] = Field(None, min_length=1, max_length=200)
    keyword_type: Optional[KeywordType] = None
    search_volume: Optional[int] = None
    competition: Optional[float] = Field(None, ge=0.0, le=1.0)
    priority: Optional[int] = Field(None, ge=1, le=10)
    is_active: Optional[bool] = None


class KeywordResponse(KeywordBase):
    """키워드 응답 스키마"""
    id: int
    cafe_id: int
    used_count: int
    last_used_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
