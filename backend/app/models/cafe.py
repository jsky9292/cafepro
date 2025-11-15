from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Cafe(Base):
    """카페 정보 모델"""
    __tablename__ = "cafes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    url = Column(String(500), nullable=True)

    # 카페 분류
    category = Column(String(100), nullable=True)  # 'hvac' or 'trade'

    # 상태
    is_active = Column(Boolean, default=True)

    # 통계
    total_members = Column(Integer, default=0)
    daily_visitors = Column(Integer, default=0)

    # 타임스탬프
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계
    keywords = relationship("Keyword", back_populates="cafe", cascade="all, delete-orphan")
    contents = relationship("Content", back_populates="cafe", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="cafe", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Cafe {self.name}>"
