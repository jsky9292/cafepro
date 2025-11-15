from sqlalchemy.orm import Session
from app.models.keyword import Keyword, KeywordType
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class KeywordManager:
    """키워드 관리 시스템"""

    def __init__(self, db: Session):
        self.db = db

    def get_next_keyword(
        self,
        cafe_id: int,
        keyword_type: Optional[KeywordType] = None,
        priority_threshold: int = 5,
    ) -> Optional[Keyword]:
        """
        다음 사용할 키워드 선택

        우선순위:
        1. priority 점수가 높은 것
        2. 사용 횟수가 적은 것
        3. 최근에 사용하지 않은 것

        Args:
            cafe_id: 카페 ID
            keyword_type: 키워드 타입 (선택)
            priority_threshold: 최소 우선순위

        Returns:
            선택된 키워드 또는 None
        """
        query = self.db.query(Keyword).filter(
            Keyword.cafe_id == cafe_id,
            Keyword.is_active == True,
            Keyword.priority >= priority_threshold,
        )

        if keyword_type:
            query = query.filter(Keyword.keyword_type == keyword_type)

        # 정렬: priority 높은 순 → used_count 낮은 순 → last_used_at 오래된 순
        query = query.order_by(
            Keyword.priority.desc(),
            Keyword.used_count.asc(),
            Keyword.last_used_at.asc().nullsfirst(),
        )

        keyword = query.first()

        if keyword:
            logger.info(
                f"Selected keyword: {keyword.keyword} "
                f"(priority: {keyword.priority}, used: {keyword.used_count})"
            )

        return keyword

    def mark_keyword_used(self, keyword_id: int) -> None:
        """키워드 사용 기록"""
        from sqlalchemy.sql import func

        keyword = self.db.query(Keyword).filter(Keyword.id == keyword_id).first()

        if keyword:
            keyword.used_count += 1
            keyword.last_used_at = func.now()
            self.db.commit()
            logger.info(f"Keyword '{keyword.keyword}' marked as used (total: {keyword.used_count})")

    def get_underused_keywords(self, cafe_id: int, limit: int = 10) -> List[Keyword]:
        """사용 빈도가 낮은 키워드 조회"""
        keywords = (
            self.db.query(Keyword)
            .filter(
                Keyword.cafe_id == cafe_id,
                Keyword.is_active == True,
            )
            .order_by(Keyword.used_count.asc(), Keyword.priority.desc())
            .limit(limit)
            .all()
        )

        return keywords

    def get_trending_keywords(self, cafe_id: int, limit: int = 10) -> List[Keyword]:
        """트렌드 키워드 조회 (높은 우선순위 + 계절성/트렌드 타입)"""
        keywords = (
            self.db.query(Keyword)
            .filter(
                Keyword.cafe_id == cafe_id,
                Keyword.is_active == True,
                Keyword.keyword_type.in_([KeywordType.TRENDING, KeywordType.SEASONAL]),
            )
            .order_by(Keyword.priority.desc(), Keyword.search_volume.desc())
            .limit(limit)
            .all()
        )

        return keywords

    def get_keyword_stats(self, cafe_id: int) -> dict:
        """키워드 사용 통계"""
        from sqlalchemy import func

        total_keywords = (
            self.db.query(func.count(Keyword.id))
            .filter(Keyword.cafe_id == cafe_id, Keyword.is_active == True)
            .scalar()
        )

        total_used = (
            self.db.query(func.sum(Keyword.used_count))
            .filter(Keyword.cafe_id == cafe_id)
            .scalar()
            or 0
        )

        avg_priority = (
            self.db.query(func.avg(Keyword.priority))
            .filter(Keyword.cafe_id == cafe_id, Keyword.is_active == True)
            .scalar()
            or 0
        )

        type_distribution = (
            self.db.query(Keyword.keyword_type, func.count(Keyword.id))
            .filter(Keyword.cafe_id == cafe_id, Keyword.is_active == True)
            .group_by(Keyword.keyword_type)
            .all()
        )

        return {
            "total_keywords": total_keywords,
            "total_used": total_used,
            "avg_priority": round(avg_priority, 2),
            "type_distribution": {ktype.value: count for ktype, count in type_distribution},
        }
