from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Template(Base):
    """콘텐츠 템플릿 모델"""
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)

    # 템플릿 정보
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)

    # 템플릿 구조
    system_prompt = Column(Text, nullable=False)
    user_prompt_template = Column(Text, nullable=False)

    # 예시
    example_output = Column(Text, nullable=True)

    # 상태
    is_active = Column(Boolean, default=True)

    # 사용 통계
    used_count = Column(Integer, default=0)

    # 타임스탬프
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계
    contents = relationship("Content", back_populates="template")

    def __repr__(self):
        return f"<Template {self.name}>"
