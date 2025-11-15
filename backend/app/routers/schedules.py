from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Schedule
from app.models.schedule import ScheduleStatus
from app.schemas import ScheduleCreate, ScheduleUpdate, ScheduleResponse
from app.services.smart_scheduler import SmartScheduler

router = APIRouter(prefix="/schedules", tags=["Schedules"])


@router.post("/", response_model=ScheduleResponse)
def create_schedule(schedule: ScheduleCreate, db: Session = Depends(get_db)):
    """스케줄 생성"""
    db_schedule = Schedule(**schedule.dict())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


@router.get("/", response_model=List[ScheduleResponse])
def list_schedules(
    cafe_id: Optional[int] = None,
    status: Optional[ScheduleStatus] = None,
    is_manual: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """스케줄 목록 조회"""
    query = db.query(Schedule)

    if cafe_id is not None:
        query = query.filter(Schedule.cafe_id == cafe_id)
    if status is not None:
        query = query.filter(Schedule.status == status)
    if is_manual is not None:
        query = query.filter(Schedule.is_manual == is_manual)

    schedules = query.order_by(Schedule.scheduled_time.desc()).offset(skip).limit(limit).all()
    return schedules


@router.get("/upcoming")
def get_upcoming_schedules(
    cafe_id: Optional[int] = None, limit: int = 10, db: Session = Depends(get_db)
):
    """다가오는 스케줄 조회"""
    query = db.query(Schedule).filter(
        Schedule.scheduled_time >= datetime.utcnow(),
        Schedule.status.in_([ScheduleStatus.PENDING, ScheduleStatus.READY]),
    )

    if cafe_id is not None:
        query = query.filter(Schedule.cafe_id == cafe_id)

    schedules = query.order_by(Schedule.scheduled_time.asc()).limit(limit).all()
    return [ScheduleResponse.from_orm(s) for s in schedules]


@router.get("/{schedule_id}", response_model=ScheduleResponse)
def get_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """스케줄 상세 조회"""
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule


@router.put("/{schedule_id}", response_model=ScheduleResponse)
def update_schedule(
    schedule_id: int, schedule_update: ScheduleUpdate, db: Session = Depends(get_db)
):
    """스케줄 수정"""
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    update_data = schedule_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule)
    return schedule


@router.delete("/{schedule_id}")
def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """스케줄 삭제"""
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    db.delete(schedule)
    db.commit()
    return {"message": "Schedule deleted successfully"}


@router.get("/cafe/{cafe_id}/stats")
def get_schedule_stats(cafe_id: int, db: Session = Depends(get_db)):
    """카페의 스케줄 통계"""
    total_schedules = (
        db.query(func.count(Schedule.id)).filter(Schedule.cafe_id == cafe_id).scalar()
    )

    status_distribution = (
        db.query(Schedule.status, func.count(Schedule.id))
        .filter(Schedule.cafe_id == cafe_id)
        .group_by(Schedule.status)
        .all()
    )

    upcoming_count = (
        db.query(func.count(Schedule.id))
        .filter(
            Schedule.cafe_id == cafe_id,
            Schedule.scheduled_time >= datetime.utcnow(),
            Schedule.status.in_([ScheduleStatus.PENDING, ScheduleStatus.READY]),
        )
        .scalar()
    )

    return {
        "total_schedules": total_schedules,
        "status_distribution": {status.value: count for status, count in status_distribution},
        "upcoming_count": upcoming_count,
    }


# ==================== 스마트 스케줄러 엔드포인트 ====================


@router.get("/smart/optimal-times")
def get_optimal_posting_times(start_hour: int = 8, end_hour: int = 23, count: int = 20):
    """최적 발행 시간대 조회"""
    scheduler = SmartScheduler(db=None)  # DB 불필요
    optimal_times = scheduler.get_optimal_posting_times(
        start_hour=start_hour, end_hour=end_hour, count=count
    )
    return {
        "start_hour": start_hour,
        "end_hour": end_hour,
        "requested_count": count,
        "optimal_times": optimal_times,
    }


@router.get("/smart/cafe/{cafe_id}/next-optimal-time")
def get_next_optimal_time(cafe_id: int, db: Session = Depends(get_db)):
    """다음 최적 발행 시간 추천"""
    scheduler = SmartScheduler(db)
    next_time = scheduler.get_next_optimal_posting_time(cafe_id)
    return next_time


@router.post("/smart/cafe/{cafe_id}/daily-plan")
def create_daily_plan(
    cafe_id: int,
    date: Optional[str] = None,
    post_count: int = 20,
    db: Session = Depends(get_db),
):
    """일일 콘텐츠 계획 생성 (DB 저장 없음, 미리보기용)"""
    scheduler = SmartScheduler(db)

    # 날짜 파싱
    if date:
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
            )
    else:
        target_date = datetime.now()

    daily_plan = scheduler.create_daily_schedule(
        cafe_id=cafe_id, date=target_date, post_count=post_count
    )

    return {
        "cafe_id": cafe_id,
        "date": target_date.strftime("%Y-%m-%d"),
        "post_count": len(daily_plan),
        "plan": daily_plan,
    }


@router.post("/smart/cafe/{cafe_id}/weekly-plan")
def create_weekly_plan(
    cafe_id: int,
    start_date: Optional[str] = None,
    posts_per_day: int = 20,
    db: Session = Depends(get_db),
):
    """주간 콘텐츠 계획 생성 (DB 저장 없음, 미리보기용)"""
    scheduler = SmartScheduler(db)

    # 날짜 파싱
    if start_date:
        try:
            target_date = datetime.strptime(start_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
            )
    else:
        target_date = datetime.now()

    weekly_plan = scheduler.create_weekly_schedule(
        cafe_id=cafe_id, start_date=target_date, posts_per_day=posts_per_day
    )

    return {
        "cafe_id": cafe_id,
        "start_date": target_date.strftime("%Y-%m-%d"),
        "posts_per_day": posts_per_day,
        "weekly_plan": weekly_plan,
    }


@router.post("/smart/cafe/{cafe_id}/auto-generate")
def auto_generate_schedule(
    cafe_id: int,
    start_date: Optional[str] = None,
    days: int = 7,
    db: Session = Depends(get_db),
):
    """자동 스케줄 생성 및 DB 저장"""
    scheduler = SmartScheduler(db)

    # 날짜 파싱
    if start_date:
        try:
            target_date = datetime.strptime(start_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
            )
    else:
        # 기본값: 내일부터
        target_date = datetime.now() + timedelta(days=1)
        target_date = target_date.replace(hour=0, minute=0, second=0, microsecond=0)

    result = scheduler.auto_generate_schedule(
        cafe_id=cafe_id, start_date=target_date, days=days
    )

    return result


@router.get("/smart/cafe/{cafe_id}/diversity-analysis")
def analyze_diversity(cafe_id: int, days: int = 7, db: Session = Depends(get_db)):
    """콘텐츠 다양성 분석"""
    scheduler = SmartScheduler(db)
    analysis = scheduler.analyze_content_diversity(cafe_id=cafe_id, days=days)
    return analysis
