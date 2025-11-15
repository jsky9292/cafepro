from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ScheduleStatus(str, enum.Enum):
    """스케줄 상태"""
    PENDING = "pending"  # 대기 중
    READY = "ready"  # 발행 준비됨
    COMPLETED = "completed"  # 완료됨
    FAILED = "failed"  # 실패
    CANCELLED = "cancelled"  # 취소됨


class Schedule(Base):
    """발행 스케줄 모델"""
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)
    content_id = Column(Integer, ForeignKey("contents.id"), nullable=True)

    # 스케줄 정보
    scheduled_time = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(SQLEnum(ScheduleStatus), default=ScheduleStatus.PENDING)

    # 실행 정보
    executed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(String(1000), nullable=True)

    # 수동/자동 구분
    is_manual = Column(Boolean, default=True)  # True: 수동 예약, False: 자동 스케줄

    # 타임스탬프
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계
    cafe = relationship("Cafe", back_populates="schedules")
    content = relationship("Content", back_populates="schedules")

    def __repr__(self):
        return f"<Schedule {self.scheduled_time} ({self.status})>"
