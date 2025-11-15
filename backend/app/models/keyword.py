from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class KeywordType(str, enum.Enum):
    """키워드 타입"""
    CORE = "core"  # 핵심 키워드
    LONGTAIL = "longtail"  # 롱테일 키워드
    SEASONAL = "seasonal"  # 계절성 키워드
    TRENDING = "trending"  # 트렌드 키워드


class Keyword(Base):
    """키워드 관리 모델"""
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)

    # 키워드 정보
    keyword = Column(String(200), nullable=False, index=True)
    keyword_type = Column(SQLEnum(KeywordType), default=KeywordType.CORE)

    # 검색량 및 경쟁도 (수동 입력 또는 예측값)
    search_volume = Column(Integer, default=0)
    competition = Column(Float, default=0.0)  # 0.0 ~ 1.0

    # 우선순위
    priority = Column(Integer, default=5)  # 1(낮음) ~ 10(높음)

    # 상태
    is_active = Column(Boolean, default=True)

    # 사용 통계
    used_count = Column(Integer, default=0)
    last_used_at = Column(DateTime(timezone=True), nullable=True)

    # 타임스탬프
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계
    cafe = relationship("Cafe", back_populates="keywords")
    contents = relationship("Content", back_populates="keyword")

    def __repr__(self):
        return f"<Keyword {self.keyword} ({self.keyword_type})>"
