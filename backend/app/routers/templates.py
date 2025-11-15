from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Template
from app.schemas import TemplateCreate, TemplateUpdate, TemplateResponse
from app.services.template_engine import TemplateEngine

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.get("/defaults")
def list_default_templates():
    """기본 템플릿 목록 조회"""
    template_engine = TemplateEngine()
    return template_engine.list_templates()


@router.post("/", response_model=TemplateResponse)
def create_template(template: TemplateCreate, db: Session = Depends(get_db)):
    """템플릿 생성"""
    db_template = Template(**template.dict())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template


@router.get("/", response_model=List[TemplateResponse])
def list_templates(
    is_active: bool = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """템플릿 목록 조회"""
    query = db.query(Template)

    if is_active is not None:
        query = query.filter(Template.is_active == is_active)

    templates = query.offset(skip).limit(limit).all()
    return templates


@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(template_id: int, db: Session = Depends(get_db)):
    """템플릿 상세 조회"""
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: int, template_update: TemplateUpdate, db: Session = Depends(get_db)
):
    """템플릿 수정"""
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    update_data = template_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)

    db.commit()
    db.refresh(template)
    return template


@router.delete("/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    """템플릿 삭제"""
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    db.delete(template)
    db.commit()
    return {"message": "Template deleted successfully"}
