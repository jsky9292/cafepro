from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ContentType(str, enum.Enum):
    """콘텐츠 타입"""
    GUIDE = "guide"  # 가이드형
    REVIEW = "review"  # 후기/사례형
    COMPARISON = "comparison"  # 비교/분석형
    QNA = "qna"  # 질문/답변형
    NEWS = "news"  # 뉴스/트렌드형


class ContentStatus(str, enum.Enum):
    """콘텐츠 상태"""
    DRAFT = "draft"  # 초안
    READY = "ready"  # 발행 준비 완료
    PUBLISHED = "published"  # 발행됨
    ARCHIVED = "archived"  # 보관됨


class Content(Base):
    """생성된 콘텐츠 모델"""
    __tablename__ = "contents"

    id = Column(Integer, primary_key=True, index=True)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)
    keyword_id = Column(Integer, ForeignKey("keywords.id"), nullable=True)
    template_id = Column(Integer, ForeignKey("templates.id"), nullable=True)

    # 콘텐츠 기본 정보
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(SQLEnum(ContentType), nullable=False)
    status = Column(SQLEnum(ContentStatus), default=ContentStatus.DRAFT)

    # 품질 점수
    quality_score = Column(Float, default=0.0)  # 0 ~ 100

    # 콘텐츠 메트릭
    character_count = Column(Integer, default=0)
    keyword_density = Column(Float, default=0.0)  # 퍼센트

    # 성과 지표 (발행 후)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)

    # 발행 정보
    published_at = Column(DateTime(timezone=True), nullable=True)
    published_url = Column(String(1000), nullable=True)

    # 타임스탬프
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계
    cafe = relationship("Cafe", back_populates="contents")
    keyword = relationship("Keyword", back_populates="contents")
    template = relationship("Template", back_populates="contents")
    schedules = relationship("Schedule", back_populates="content")

    def __repr__(self):
        return f"<Content {self.title[:30]}... ({self.status})>"
