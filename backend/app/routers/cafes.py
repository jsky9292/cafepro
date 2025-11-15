from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Cafe
from app.schemas import CafeCreate, CafeUpdate, CafeResponse

router = APIRouter(prefix="/cafes", tags=["Cafes"])


@router.post("/", response_model=CafeResponse)
def create_cafe(cafe: CafeCreate, db: Session = Depends(get_db)):
    """카페 생성"""
    db_cafe = Cafe(**cafe.dict())
    db.add(db_cafe)
    db.commit()
    db.refresh(db_cafe)
    return db_cafe


@router.get("/", response_model=List[CafeResponse])
def list_cafes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """카페 목록 조회"""
    cafes = db.query(Cafe).offset(skip).limit(limit).all()
    return cafes


@router.get("/{cafe_id}", response_model=CafeResponse)
def get_cafe(cafe_id: int, db: Session = Depends(get_db)):
    """카페 상세 조회"""
    cafe = db.query(Cafe).filter(Cafe.id == cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")
    return cafe


@router.put("/{cafe_id}", response_model=CafeResponse)
def update_cafe(cafe_id: int, cafe_update: CafeUpdate, db: Session = Depends(get_db)):
    """카페 수정"""
    cafe = db.query(Cafe).filter(Cafe.id == cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")

    update_data = cafe_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cafe, field, value)

    db.commit()
    db.refresh(cafe)
    return cafe


@router.delete("/{cafe_id}")
def delete_cafe(cafe_id: int, db: Session = Depends(get_db)):
    """카페 삭제"""
    cafe = db.query(Cafe).filter(Cafe.id == cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")

    db.delete(cafe)
    db.commit()
    return {"message": "Cafe deleted successfully"}
