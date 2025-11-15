from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Keyword
from app.models.keyword import KeywordType
from app.schemas import KeywordCreate, KeywordUpdate, KeywordResponse
from app.services.keyword_manager import KeywordManager

router = APIRouter(prefix="/keywords", tags=["Keywords"])


@router.post("/", response_model=KeywordResponse)
def create_keyword(keyword: KeywordCreate, db: Session = Depends(get_db)):
    """키워드 생성"""
    db_keyword = Keyword(**keyword.dict())
    db.add(db_keyword)
    db.commit()
    db.refresh(db_keyword)
    return db_keyword


@router.get("/", response_model=List[KeywordResponse])
def list_keywords(
    cafe_id: Optional[int] = None,
    keyword_type: Optional[KeywordType] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """키워드 목록 조회"""
    query = db.query(Keyword)

    if cafe_id is not None:
        query = query.filter(Keyword.cafe_id == cafe_id)
    if keyword_type is not None:
        query = query.filter(Keyword.keyword_type == keyword_type)
    if is_active is not None:
        query = query.filter(Keyword.is_active == is_active)

    keywords = query.offset(skip).limit(limit).all()
    return keywords


@router.get("/{keyword_id}", response_model=KeywordResponse)
def get_keyword(keyword_id: int, db: Session = Depends(get_db)):
    """키워드 상세 조회"""
    keyword = db.query(Keyword).filter(Keyword.id == keyword_id).first()
    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")
    return keyword


@router.put("/{keyword_id}", response_model=KeywordResponse)
def update_keyword(
    keyword_id: int, keyword_update: KeywordUpdate, db: Session = Depends(get_db)
):
    """키워드 수정"""
    keyword = db.query(Keyword).filter(Keyword.id == keyword_id).first()
    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    update_data = keyword_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(keyword, field, value)

    db.commit()
    db.refresh(keyword)
    return keyword


@router.delete("/{keyword_id}")
def delete_keyword(keyword_id: int, db: Session = Depends(get_db)):
    """키워드 삭제"""
    keyword = db.query(Keyword).filter(Keyword.id == keyword_id).first()
    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    db.delete(keyword)
    db.commit()
    return {"message": "Keyword deleted successfully"}


@router.get("/cafe/{cafe_id}/stats")
def get_keyword_stats(cafe_id: int, db: Session = Depends(get_db)):
    """카페의 키워드 통계"""
    keyword_manager = KeywordManager(db)
    stats = keyword_manager.get_keyword_stats(cafe_id)
    return stats


@router.get("/cafe/{cafe_id}/next")
def get_next_keyword(
    cafe_id: int,
    keyword_type: Optional[KeywordType] = None,
    priority_threshold: int = 5,
    db: Session = Depends(get_db),
):
    """다음 사용할 키워드 조회"""
    keyword_manager = KeywordManager(db)
    keyword = keyword_manager.get_next_keyword(cafe_id, keyword_type, priority_threshold)

    if not keyword:
        raise HTTPException(status_code=404, detail="No suitable keyword found")

    return KeywordResponse.from_orm(keyword)


@router.get("/cafe/{cafe_id}/underused")
def get_underused_keywords(
    cafe_id: int, limit: int = 10, db: Session = Depends(get_db)
):
    """사용 빈도가 낮은 키워드 목록"""
    keyword_manager = KeywordManager(db)
    keywords = keyword_manager.get_underused_keywords(cafe_id, limit)
    return [KeywordResponse.from_orm(k) for k in keywords]


@router.get("/cafe/{cafe_id}/trending")
def get_trending_keywords(
    cafe_id: int, limit: int = 10, db: Session = Depends(get_db)
):
    """트렌드 키워드 목록"""
    keyword_manager = KeywordManager(db)
    keywords = keyword_manager.get_trending_keywords(cafe_id, limit)
    return [KeywordResponse.from_orm(k) for k in keywords]
