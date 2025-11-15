from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.content import ContentType, ContentStatus


class ContentBase(BaseModel):
    """콘텐츠 기본 스키마"""
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    content_type: ContentType
    status: ContentStatus = ContentStatus.DRAFT


class ContentCreate(ContentBase):
    """콘텐츠 생성 스키마"""
    cafe_id: int
    keyword_id: Optional[int] = None
    template_id: Optional[int] = None
    quality_score: Optional[float] = None
    character_count: Optional[int] = None
    keyword_density: Optional[float] = None


class ContentUpdate(BaseModel):
    """콘텐츠 업데이트 스키마"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = Field(None, min_length=1)
    content_type: Optional[ContentType] = None
    status: Optional[ContentStatus] = None
    quality_score: Optional[float] = None
    views: Optional[int] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    published_at: Optional[datetime] = None
    published_url: Optional[str] = None


class ContentResponse(ContentBase):
    """콘텐츠 응답 스키마"""
    id: int
    cafe_id: int
    keyword_id: Optional[int] = None
    template_id: Optional[int] = None
    quality_score: float
    character_count: int
    keyword_density: float
    views: int
    likes: int
    comments: int
    published_at: Optional[datetime] = None
    published_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ContentGenerateRequest(BaseModel):
    """콘텐츠 생성 요청 스키마 - 카페 역할 지원"""
    cafe_id: int
    keyword_id: Optional[int] = None
    keyword_text: Optional[str] = None  # 직접 키워드 입력
    template_id: Optional[int] = None
    template_type: Optional[str] = None  # 고급 템플릿 타입 (price_info, troubleshooting 등)
    content_type: ContentType = ContentType.GUIDE
    additional_instructions: Optional[str] = None
    auto_select_template: bool = False  # 🚨 False로 변경 - 기본 카페 템플릿 사용 (200-800자)
    use_naver_cafe_format: bool = False  # 🚨 False로 변경 - 불필요한 포맷팅 제거
    generate_images: bool = False  # 이미지 자동 생성 여부
    image_count: int = 1  # 생성할 이미지 수 (1-3)
    naver_analysis: Optional[Dict[str, Any]] = None  # 네이버 검색 분석 결과
    cafe_role: str = "member"  # 카페 역할: admin, staff, member


class BatchContentGenerateRequest(BaseModel):
    """배치 콘텐츠 생성 요청 스키마"""
    cafe_id: int
    keyword_text: str  # 키워드
    titles: list[str]  # 생성할 제목 리스트
    naver_analysis: Optional[Dict[str, Any]] = None  # 네이버 검색 분석 결과
    additional_instructions: Optional[str] = None
