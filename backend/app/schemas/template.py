from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TemplateBase(BaseModel):
    """템플릿 기본 스키마"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    system_prompt: str = Field(..., min_length=1)
    user_prompt_template: str = Field(..., min_length=1)
    example_output: Optional[str] = None
    is_active: bool = True


class TemplateCreate(TemplateBase):
    """템플릿 생성 스키마"""
    pass


class TemplateUpdate(BaseModel):
    """템플릿 업데이트 스키마"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    system_prompt: Optional[str] = Field(None, min_length=1)
    user_prompt_template: Optional[str] = Field(None, min_length=1)
    example_output: Optional[str] = None
    is_active: Optional[bool] = None


class TemplateResponse(TemplateBase):
    """템플릿 응답 스키마"""
    id: int
    used_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
