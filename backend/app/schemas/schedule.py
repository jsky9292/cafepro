from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.schedule import ScheduleStatus


class ScheduleBase(BaseModel):
    """스케줄 기본 스키마"""
    scheduled_time: datetime
    is_manual: bool = True


class ScheduleCreate(ScheduleBase):
    """스케줄 생성 스키마"""
    cafe_id: int
    content_id: Optional[int] = None


class ScheduleUpdate(BaseModel):
    """스케줄 업데이트 스키마"""
    scheduled_time: Optional[datetime] = None
    status: Optional[ScheduleStatus] = None
    content_id: Optional[int] = None
    executed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ScheduleResponse(ScheduleBase):
    """스케줄 응답 스키마"""
    id: int
    cafe_id: int
    content_id: Optional[int] = None
    status: ScheduleStatus
    executed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
