"""
스마트 스케줄러 서비스

시간대별 콘텐츠 발행 최적화
- 피크 타임 분석 (08:00, 12:00, 19:00)
- 자동 스케줄 생성
- 콘텐츠 다양성 관리
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models import Content, Schedule, Keyword, Cafe
from app.models.content import ContentStatus
from app.services.advanced_template_engine import AdvancedTemplateEngine
from app.services.keyword_manager import KeywordManager


class SmartScheduler:
    """스마트 스케줄링 엔진"""

    # 피크 타임 (시간, 가중치)
    PEAK_TIMES = [
        {"hour": 8, "weight": 7, "reason": "출근 시간대 - 모바일 체크"},
        {"hour": 12, "weight": 10, "reason": "점심 시간대 - 최고 트래픽"},
        {"hour": 14, "weight": 6, "reason": "오후 업무 중 휴식"},
        {"hour": 18, "weight": 8, "reason": "퇴근 시작 시간대"},
        {"hour": 19, "weight": 9, "reason": "저녁 시간대 - 활발한 활동"},
        {"hour": 21, "weight": 7, "reason": "저녁 여가 시간"},
        {"hour": 23, "weight": 5, "reason": "취침 전 확인"},
    ]

    def __init__(self, db: Session):
        self.db = db
        self.advanced_engine = AdvancedTemplateEngine()
        self.keyword_manager = KeywordManager(db)

    def get_optimal_posting_times(
        self, start_hour: int = 8, end_hour: int = 23, count: int = 20
    ) -> List[Dict]:
        """
        최적의 발행 시간 리스트 생성

        Args:
            start_hour: 시작 시간 (기본: 8시)
            end_hour: 종료 시간 (기본: 23시)
            count: 필요한 시간 수 (기본: 20개)

        Returns:
            시간별 정보 리스트
        """
        # 피크 타임을 우선적으로 선택
        peak_hours = [pt["hour"] for pt in self.PEAK_TIMES]
        peak_hours = [h for h in peak_hours if start_hour <= h <= end_hour]

        # 피크 타임으로 기본 시간대 채우기
        optimal_times = []
        for peak_time in self.PEAK_TIMES:
            if len(optimal_times) >= count:
                break
            if start_hour <= peak_time["hour"] <= end_hour:
                optimal_times.append(
                    {
                        "hour": peak_time["hour"],
                        "weight": peak_time["weight"],
                        "reason": peak_time["reason"],
                        "is_peak": True,
                    }
                )

        # 부족하면 비-피크 시간으로 채우기
        if len(optimal_times) < count:
            non_peak_hours = [
                h for h in range(start_hour, end_hour + 1) if h not in peak_hours
            ]
            for hour in non_peak_hours:
                if len(optimal_times) >= count:
                    break
                optimal_times.append(
                    {
                        "hour": hour,
                        "weight": 3,
                        "reason": "일반 시간대",
                        "is_peak": False,
                    }
                )

        # 시간순 정렬
        optimal_times.sort(key=lambda x: x["hour"])

        return optimal_times[:count]

    def create_daily_schedule(
        self, cafe_id: int, date: datetime, post_count: int = 20
    ) -> List[Dict]:
        """
        특정 날짜의 일일 스케줄 생성

        Args:
            cafe_id: 카페 ID
            date: 스케줄 날짜
            post_count: 일일 포스트 수 (기본: 20개)

        Returns:
            스케줄 정보 리스트
        """
        # 카페 정보 조회
        cafe = self.db.query(Cafe).filter(Cafe.id == cafe_id).first()
        if not cafe:
            raise ValueError(f"Cafe {cafe_id} not found")

        # 최적 시간대 가져오기
        optimal_times = self.get_optimal_posting_times(count=post_count)

        # 콘텐츠 계획 생성 (템플릿 분배)
        content_plan = self.advanced_engine.create_content_plan(
            cafe_category=cafe.category or "other", daily_count=post_count
        )

        # 스케줄 조합
        schedule = []
        for i, (time_slot, content_item) in enumerate(zip(optimal_times, content_plan)):
            # 해당 시간에 맞는 키워드 선택
            keyword = self.keyword_manager.get_next_keyword(cafe_id)

            scheduled_time = datetime(
                date.year, date.month, date.day, time_slot["hour"], 0, 0
            )

            schedule.append(
                {
                    "order": i + 1,
                    "scheduled_time": scheduled_time,
                    "hour": time_slot["hour"],
                    "is_peak": time_slot["is_peak"],
                    "peak_reason": time_slot["reason"],
                    "template_type": content_item["template_type"],
                    "template_name": content_item["template_name"],
                    "template_category": content_item["category"],
                    "keyword": keyword.keyword if keyword else None,
                    "keyword_id": keyword.id if keyword else None,
                }
            )

        return schedule

    def create_weekly_schedule(
        self, cafe_id: int, start_date: datetime, posts_per_day: int = 20
    ) -> Dict[str, List[Dict]]:
        """
        주간 스케줄 생성 (7일)

        Args:
            cafe_id: 카페 ID
            start_date: 시작 날짜
            posts_per_day: 일일 포스트 수

        Returns:
            날짜별 스케줄 딕셔너리
        """
        weekly_schedule = {}

        for day in range(7):
            current_date = start_date + timedelta(days=day)
            date_key = current_date.strftime("%Y-%m-%d")

            daily_schedule = self.create_daily_schedule(
                cafe_id=cafe_id, date=current_date, post_count=posts_per_day
            )

            weekly_schedule[date_key] = {
                "date": current_date,
                "day_of_week": current_date.strftime("%A"),
                "schedule": daily_schedule,
                "total_posts": len(daily_schedule),
            }

        return weekly_schedule

    def analyze_content_diversity(self, cafe_id: int, days: int = 7) -> Dict:
        """
        최근 콘텐츠 다양성 분석

        Args:
            cafe_id: 카페 ID
            days: 분석 기간 (일)

        Returns:
            다양성 분석 결과
        """
        since_date = datetime.now() - timedelta(days=days)

        # 최근 콘텐츠 조회
        contents = (
            self.db.query(Content)
            .filter(
                and_(
                    Content.cafe_id == cafe_id,
                    Content.created_at >= since_date,
                )
            )
            .all()
        )

        if not contents:
            return {
                "total_contents": 0,
                "diversity_score": 0,
                "message": "분석할 콘텐츠가 없습니다",
            }

        # 타입별 분포
        type_distribution = {}
        for content in contents:
            content_type = content.content_type.value
            type_distribution[content_type] = type_distribution.get(content_type, 0) + 1

        # 키워드 다양성
        unique_keywords = len(set(c.keyword_id for c in contents if c.keyword_id))
        total_keywords = self.db.query(Keyword).filter(Keyword.cafe_id == cafe_id).count()

        # 다양성 점수 계산 (0-100)
        type_diversity = len(type_distribution) / 15 * 100  # 15개 템플릿 기준
        keyword_diversity = (
            (unique_keywords / total_keywords * 100) if total_keywords > 0 else 0
        )

        diversity_score = (type_diversity * 0.6 + keyword_diversity * 0.4)

        return {
            "period_days": days,
            "total_contents": len(contents),
            "type_distribution": type_distribution,
            "unique_types": len(type_distribution),
            "unique_keywords": unique_keywords,
            "total_keywords_available": total_keywords,
            "type_diversity_score": round(type_diversity, 2),
            "keyword_diversity_score": round(keyword_diversity, 2),
            "overall_diversity_score": round(diversity_score, 2),
            "recommendation": self._get_diversity_recommendation(diversity_score),
        }

    def _get_diversity_recommendation(self, score: float) -> str:
        """다양성 점수에 따른 추천 메시지"""
        if score >= 80:
            return "✅ 매우 다양한 콘텐츠를 생성하고 있습니다!"
        elif score >= 60:
            return "👍 양호한 다양성입니다. 키워드를 더 추가해보세요."
        elif score >= 40:
            return "⚠️ 콘텐츠가 다소 반복적입니다. 다양한 템플릿을 사용하세요."
        else:
            return "❌ 콘텐츠 다양성이 부족합니다. 새로운 키워드와 템플릿을 적극 활용하세요."

    def get_next_optimal_posting_time(self, cafe_id: int) -> Dict:
        """
        다음 최적 발행 시간 추천

        Args:
            cafe_id: 카페 ID

        Returns:
            다음 발행 시간 정보
        """
        now = datetime.now()
        current_hour = now.hour

        # 오늘 남은 피크 타임 찾기
        remaining_peaks = [
            pt for pt in self.PEAK_TIMES if pt["hour"] > current_hour
        ]

        if remaining_peaks:
            next_peak = remaining_peaks[0]
            next_time = datetime(
                now.year, now.month, now.day, next_peak["hour"], 0, 0
            )
        else:
            # 오늘 피크 타임이 없으면 내일 첫 피크 타임
            tomorrow = now + timedelta(days=1)
            next_peak = self.PEAK_TIMES[0]
            next_time = datetime(
                tomorrow.year, tomorrow.month, tomorrow.day, next_peak["hour"], 0, 0
            )

        # 시간차 계산
        time_until = next_time - now
        hours_until = time_until.total_seconds() / 3600

        return {
            "current_time": now,
            "next_optimal_time": next_time,
            "hours_until": round(hours_until, 1),
            "peak_weight": next_peak["weight"],
            "reason": next_peak["reason"],
            "is_today": next_time.date() == now.date(),
        }

    def auto_generate_schedule(
        self, cafe_id: int, start_date: Optional[datetime] = None, days: int = 7
    ) -> Dict:
        """
        자동 스케줄 생성 (DB 저장 포함)

        Args:
            cafe_id: 카페 ID
            start_date: 시작 날짜 (기본: 내일)
            days: 생성할 일수

        Returns:
            생성된 스케줄 요약
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

        all_schedules = []

        for day in range(days):
            current_date = start_date + timedelta(days=day)
            daily_schedule = self.create_daily_schedule(
                cafe_id=cafe_id, date=current_date, post_count=20
            )

            for item in daily_schedule:
                # DB에 스케줄 저장
                schedule_obj = Schedule(
                    cafe_id=cafe_id,
                    keyword_id=item["keyword_id"],
                    scheduled_at=item["scheduled_time"],
                    content_type=item["template_type"],
                    status="pending",
                    notes=f"{item['template_name']} - {item['peak_reason']}",
                )
                self.db.add(schedule_obj)
                all_schedules.append(item)

        self.db.commit()

        return {
            "cafe_id": cafe_id,
            "start_date": start_date,
            "end_date": start_date + timedelta(days=days - 1),
            "total_days": days,
            "total_schedules": len(all_schedules),
            "schedules_per_day": len(all_schedules) // days if days > 0 else 0,
            "message": f"{days}일간 {len(all_schedules)}개 스케줄이 자동 생성되었습니다.",
        }
