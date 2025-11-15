from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
from app.database import get_db
from app.models import Content, Keyword, Cafe
from app.models.content import ContentType, ContentStatus
from app.schemas import ContentCreate, ContentUpdate, ContentResponse, ContentGenerateRequest, BatchContentGenerateRequest
from app.services.content_generator import ContentGenerator
from app.services.quality_checker import QualityChecker
from app.services.template_engine import TemplateEngine
from app.services.advanced_template_engine import AdvancedTemplateEngine
from app.services.keyword_manager import KeywordManager
from app.services.image_generator import ImageGenerator
from app.services.naver_cafe_formatter import NaverCafeFormatter
from app.config import settings

router = APIRouter(prefix="/contents", tags=["Contents"])


@router.post("/", response_model=ContentResponse)
def create_content(content: ContentCreate, db: Session = Depends(get_db)):
    """콘텐츠 생성 (수동)"""
    # 글자수 계산
    char_count = len(content.content.replace(" ", "").replace("\n", ""))

    db_content = Content(
        **content.dict(),
        character_count=char_count if content.character_count is None else content.character_count,
    )
    db.add(db_content)
    db.commit()
    db.refresh(db_content)
    return db_content


@router.post("/generate", response_model=ContentResponse)
async def generate_content(request: ContentGenerateRequest, db: Session = Depends(get_db)):
    """콘텐츠 자동 생성 (GPT) - 고급 템플릿 엔진 사용"""

    # 카페 정보 조회
    cafe = db.query(Cafe).filter(Cafe.id == request.cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")

    # 키워드 결정
    if request.keyword_id:
        keyword_obj = db.query(Keyword).filter(Keyword.id == request.keyword_id).first()
        if not keyword_obj:
            raise HTTPException(status_code=404, detail="Keyword not found")
        keyword_text = keyword_obj.keyword
        keyword_id = request.keyword_id
    elif request.keyword_text:
        keyword_text = request.keyword_text
        keyword_id = None
    else:
        # 자동으로 다음 키워드 선택
        keyword_manager = KeywordManager(db)
        keyword_obj = keyword_manager.get_next_keyword(request.cafe_id)
        if not keyword_obj:
            raise HTTPException(status_code=404, detail="No suitable keyword found")
        keyword_text = keyword_obj.keyword
        keyword_id = keyword_obj.id

    # 고급 템플릿 엔진 초기화
    advanced_engine = AdvancedTemplateEngine()

    # 템플릿 선택 로직
    if request.template_type:
        # 사용자가 직접 템플릿 타입 지정
        template_type = request.template_type
    elif request.auto_select_template:
        # 시간 기반 자동 선택 (현재 시간)
        current_hour = datetime.now().hour
        template_data = advanced_engine.get_template_by_time(current_hour)
        template_type = template_data["type"]  # 수정: type 키의 값을 가져옴

        # 카페 카테고리 기반 최적화 확인
        if cafe.category:
            optimized_templates = advanced_engine.get_cafe_optimized_templates(cafe.category)
            # 시간 기반 선택이 카페에 최적화되지 않았다면 가중치 기반 선택
            if template_type not in optimized_templates:
                weighted_template = advanced_engine.get_template_by_weight()  # 기본 가중치 사용
                template_type = weighted_template["type"]  # 수정: type 키의 값을 가져옴
    else:
        # 기본 템플릿 엔진 사용 (하위 호환성)
        template_engine = TemplateEngine()
        prompts = template_engine.format_prompt(request.content_type.value, keyword_text)

        # GPT로 콘텐츠 생성
        content_generator = ContentGenerator()
        result = await content_generator.generate_content(
            keyword=keyword_text,
            content_type=request.content_type.value,
            template_prompt=prompts["user_prompt"],
            additional_instructions=request.additional_instructions,
            min_length=settings.MIN_CONTENT_LENGTH,
            max_length=settings.MAX_CONTENT_LENGTH,
            naver_analysis=request.naver_analysis,  # 네이버 분석 결과 전달
            cafe_role=request.cafe_role,  # 카페 역할 전달
        )

        # 품질 검증 및 저장은 아래에서 공통으로 처리
        template_type = request.content_type.value

    # 고급 템플릿 사용 시
    if request.auto_select_template or request.template_type:
        prompts = advanced_engine.format_prompt(template_type, keyword_text)

        # GPT로 콘텐츠 생성
        content_generator = ContentGenerator()
        result = await content_generator.generate_content(
            keyword=keyword_text,
            content_type=template_type,
            template_prompt=prompts["user_prompt"],
            additional_instructions=request.additional_instructions,
            min_length=settings.MIN_CONTENT_LENGTH,
            max_length=settings.MAX_CONTENT_LENGTH,
            naver_analysis=request.naver_analysis,  # 네이버 분석 결과 전달
            cafe_role=request.cafe_role,  # 카페 역할 전달
        )

    # 이미지 생성 (선택적)
    image_urls = []
    if request.generate_images:
        try:
            image_gen = ImageGenerator(api_key=settings.OPENAI_API_KEY)
            if request.image_count > 1:
                image_results = image_gen.generate_multiple_images(
                    keyword=keyword_text,
                    content_title=result["title"],
                    template_type=template_type if request.auto_select_template or request.template_type else request.content_type.value,
                    count=min(request.image_count, 3),
                )
                image_urls = [img.get("image_url") for img in image_results if img.get("success")]
            else:
                image_result = image_gen.generate_image(
                    keyword=keyword_text,
                    content_title=result["title"],
                    template_type=template_type if request.auto_select_template or request.template_type else request.content_type.value,
                )
                if image_result.get("success"):
                    image_urls = [image_result.get("image_url")]
        except Exception as e:
            print(f"이미지 생성 실패: {e}")

    # 네이버 카페 포맷 적용 (선택적)
    final_title = result["title"]
    final_content = result["content"]

    if request.use_naver_cafe_format:
        formatter = NaverCafeFormatter()
        formatted = formatter.format_with_images(
            title=result["title"],
            content=result["content"],
            template_type=template_type if request.auto_select_template or request.template_type else request.content_type.value,
            keyword=keyword_text,
            image_urls=image_urls if image_urls else None,
        )
        final_title = formatted["title"]
        final_content = formatted["content"]

    # 🚨 강제 글자수 제한 (200-800자)
    total_chars = len(final_title) + len(final_content)
    print(f"[CHAR LIMIT CHECK] Total chars BEFORE truncation: {total_chars}")
    print(f"[CHAR LIMIT CHECK] MAX_CONTENT_LENGTH: {settings.MAX_CONTENT_LENGTH}")
    if total_chars > settings.MAX_CONTENT_LENGTH:
        print(f"[TRUNCATING] Content too long ({total_chars} chars), truncating to {settings.MAX_CONTENT_LENGTH}")
        logger.warning(f"Content too long ({total_chars} chars), truncating to {settings.MAX_CONTENT_LENGTH}")
        allowed_content_length = settings.MAX_CONTENT_LENGTH - len(final_title) - 20
        if allowed_content_length > 100:
            final_content = final_content[:allowed_content_length] + "\n\n(계속...)"
        else:
            # 제목이 너무 긴 경우
            final_title = final_title[:60]
            final_content = final_content[:settings.MAX_CONTENT_LENGTH - 70] + "\n\n(계속...)"
        print(f"[TRUNCATED] New length: {len(final_title) + len(final_content)} chars")
        logger.info(f"Truncated to {len(final_title) + len(final_content)} chars")
    else:
        print(f"[NO TRUNCATION] Content is within limit")

    # 품질 검증 (포맷 적용 후)
    quality_checker = QualityChecker(
        min_length=settings.MIN_CONTENT_LENGTH,
        max_length=settings.MAX_CONTENT_LENGTH,
        min_keyword_density=settings.KEYWORD_DENSITY_MIN,
        max_keyword_density=settings.KEYWORD_DENSITY_MAX,
        quality_threshold=settings.QUALITY_THRESHOLD,
    )

    quality_result = quality_checker.check_quality(
        title=final_title,
        content=final_content,
        keyword=keyword_text,
    )

    # DB에 저장
    db_content = Content(
        cafe_id=request.cafe_id,
        keyword_id=keyword_id,
        template_id=request.template_id,
        title=final_title,
        content=final_content,
        content_type=request.content_type,
        status=ContentStatus.READY if quality_result["passed"] else ContentStatus.DRAFT,
        quality_score=quality_result["total_score"],
        character_count=quality_result["character_count"],
        keyword_density=quality_result["keyword_density"],
    )

    db.add(db_content)
    db.commit()
    db.refresh(db_content)

    # 키워드 사용 기록
    if keyword_id:
        keyword_manager = KeywordManager(db)
        keyword_manager.mark_keyword_used(keyword_id)

    return db_content


@router.get("/", response_model=List[ContentResponse])
def list_contents(
    cafe_id: Optional[int] = None,
    status: Optional[ContentStatus] = None,
    content_type: Optional[ContentType] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """콘텐츠 목록 조회"""
    query = db.query(Content)

    if cafe_id is not None:
        query = query.filter(Content.cafe_id == cafe_id)
    if status is not None:
        query = query.filter(Content.status == status)
    if content_type is not None:
        query = query.filter(Content.content_type == content_type)

    contents = query.order_by(Content.created_at.desc()).offset(skip).limit(limit).all()
    return contents


@router.get("/{content_id}", response_model=ContentResponse)
def get_content(content_id: int, db: Session = Depends(get_db)):
    """콘텐츠 상세 조회"""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    return content


@router.put("/{content_id}", response_model=ContentResponse)
def update_content(
    content_id: int, content_update: ContentUpdate, db: Session = Depends(get_db)
):
    """콘텐츠 수정"""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    update_data = content_update.dict(exclude_unset=True)

    # 본문이 수정되면 글자수 재계산
    if "content" in update_data:
        char_count = len(update_data["content"].replace(" ", "").replace("\n", ""))
        update_data["character_count"] = char_count

    for field, value in update_data.items():
        setattr(content, field, value)

    db.commit()
    db.refresh(content)
    return content


@router.delete("/{content_id}")
def delete_content(content_id: int, db: Session = Depends(get_db)):
    """콘텐츠 삭제"""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    db.delete(content)
    db.commit()
    return {"message": "Content deleted successfully"}


@router.get("/cafe/{cafe_id}/stats")
def get_content_stats(cafe_id: int, db: Session = Depends(get_db)):
    """카페의 콘텐츠 통계"""
    total_contents = (
        db.query(func.count(Content.id)).filter(Content.cafe_id == cafe_id).scalar()
    )

    status_distribution = (
        db.query(Content.status, func.count(Content.id))
        .filter(Content.cafe_id == cafe_id)
        .group_by(Content.status)
        .all()
    )

    type_distribution = (
        db.query(Content.content_type, func.count(Content.id))
        .filter(Content.cafe_id == cafe_id)
        .group_by(Content.content_type)
        .all()
    )

    avg_quality_score = (
        db.query(func.avg(Content.quality_score))
        .filter(Content.cafe_id == cafe_id)
        .scalar()
        or 0
    )

    total_views = (
        db.query(func.sum(Content.views)).filter(Content.cafe_id == cafe_id).scalar() or 0
    )

    return {
        "total_contents": total_contents,
        "status_distribution": {status.value: count for status, count in status_distribution},
        "type_distribution": {ctype.value: count for ctype, count in type_distribution},
        "avg_quality_score": round(avg_quality_score, 2),
        "total_views": total_views,
    }


@router.get("/cafe/{cafe_id}/content-plan")
def get_content_plan(cafe_id: int, daily_count: int = 20, db: Session = Depends(get_db)):
    """카페의 일일 콘텐츠 계획 생성"""
    cafe = db.query(Cafe).filter(Cafe.id == cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")

    advanced_engine = AdvancedTemplateEngine()
    plan = advanced_engine.create_content_plan(
        cafe_category=cafe.category or "other", daily_count=daily_count
    )

    return {
        "cafe_id": cafe_id,
        "cafe_name": cafe.name,
        "cafe_category": cafe.category,
        "daily_count": daily_count,
        "plan": plan,
    }


@router.get("/templates/available")
def get_available_templates(cafe_category: Optional[str] = None):
    """사용 가능한 고급 템플릿 목록 조회"""
    advanced_engine = AdvancedTemplateEngine()

    if cafe_category:
        # 카페 카테고리별 최적화된 템플릿
        optimized = advanced_engine.get_cafe_optimized_templates(cafe_category)
        all_templates = advanced_engine.get_all_templates()

        return {
            "cafe_category": cafe_category,
            "optimized_templates": [
                {
                    "type": template_type,
                    "name": all_templates[template_type]["name"],
                    "category": all_templates[template_type]["category"],
                    "weight": all_templates[template_type]["weight"],
                    "best_time": all_templates[template_type]["best_time"],
                }
                for template_type in optimized
            ],
            "all_templates": [
                {
                    "type": template_type,
                    "name": data["name"],
                    "category": data["category"],
                    "weight": data["weight"],
                    "best_time": data["best_time"],
                }
                for template_type, data in all_templates.items()
            ],
        }
    else:
        # 모든 템플릿
        all_templates = advanced_engine.get_all_templates()
        return {
            "templates": [
                {
                    "type": template_type,
                    "name": data["name"],
                    "category": data["category"],
                    "weight": data["weight"],
                    "best_time": data["best_time"],
                }
                for template_type, data in all_templates.items()
            ]
        }


@router.get("/templates/recommend")
def get_template_recommendation(cafe_category: Optional[str] = None, current_hour: Optional[int] = None):
    """현재 시간과 카페 카테고리 기반 템플릿 추천"""
    advanced_engine = AdvancedTemplateEngine()

    if current_hour is None:
        current_hour = datetime.now().hour

    # 시간 기반 추천
    time_based = advanced_engine.get_template_by_time(current_hour)
    time_based_type = list(time_based.keys())[0]

    # 카페 카테고리 기반 추천
    category_based = None
    if cafe_category:
        category_templates = advanced_engine.get_cafe_optimized_templates(cafe_category)
        category_based = category_templates

    # 가중치 기반 추천
    weight_based = advanced_engine.get_template_by_weight(cafe_category)
    weight_based_type = list(weight_based.keys())[0]

    return {
        "current_hour": current_hour,
        "cafe_category": cafe_category,
        "recommendations": {
            "time_based": {
                "template_type": time_based_type,
                "template_name": time_based[time_based_type]["name"],
                "reason": f"{current_hour}시에 최적화된 템플릿",
            },
            "weight_based": {
                "template_type": weight_based_type,
                "template_name": weight_based[weight_based_type]["name"],
                "reason": "가중치 기반 확률적 선택",
            },
            "category_based": {
                "templates": category_based,
                "reason": f"{cafe_category} 카페에 최적화된 템플릿",
            } if category_based else None,
        },
    }


# ==================== 이미지 생성 엔드포인트 ====================


@router.post("/images/generate")
def generate_content_image(
    keyword: str,
    content_title: str,
    template_type: str = "guide",
    count: int = 1,
):
    """
    콘텐츠용 이미지 생성 (DALL-E 3 사용)

    Args:
        keyword: 키워드
        content_title: 콘텐츠 제목
        template_type: 템플릿 타입
        count: 생성할 이미지 수 (1-3)
    """
    if not settings.OPENAI_API_KEY:
        return {
            "success": False,
            "error": "OpenAI API key not configured",
            "message": "OPENAI_API_KEY 환경변수를 설정해주세요",
        }

    try:
        image_gen = ImageGenerator(api_key=settings.OPENAI_API_KEY)

        if count > 1:
            results = image_gen.generate_multiple_images(
                keyword=keyword,
                content_title=content_title,
                template_type=template_type,
                count=min(count, 3),  # 최대 3개
            )
            return {
                "success": True,
                "count": len(results),
                "images": results,
            }
        else:
            result = image_gen.generate_image(
                keyword=keyword,
                content_title=content_title,
                template_type=template_type,
            )
            return result

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "이미지 생성 중 오류가 발생했습니다",
        }


@router.post("/{content_id}/generate-image")
def generate_image_for_content(content_id: int, count: int = 1, db: Session = Depends(get_db)):
    """
    기존 콘텐츠에 이미지 추가 생성

    Args:
        content_id: 콘텐츠 ID
        count: 생성할 이미지 수
    """
    # 콘텐츠 조회
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    # 키워드 조회
    keyword_text = "관련 내용"
    if content.keyword_id:
        keyword_obj = db.query(Keyword).filter(Keyword.id == content.keyword_id).first()
        if keyword_obj:
            keyword_text = keyword_obj.keyword

    # 이미지 생성
    try:
        image_gen = ImageGenerator(api_key=settings.OPENAI_API_KEY)

        if count > 1:
            results = image_gen.generate_multiple_images(
                keyword=keyword_text,
                content_title=content.title,
                template_type=content.content_type.value,
                count=min(count, 3),
            )
            return {
                "success": True,
                "content_id": content_id,
                "count": len(results),
                "images": results,
            }
        else:
            result = image_gen.generate_image(
                keyword=keyword_text,
                content_title=content.title,
                template_type=content.content_type.value,
            )
            return {
                "success": True,
                "content_id": content_id,
                "image": result,
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "content_id": content_id,
            "message": "이미지 생성 중 오류가 발생했습니다",
        }


@router.post("/batch-generate")
async def batch_generate_content(
    request: BatchContentGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    배치 콘텐츠 생성 - 제목 리스트를 받아서 한번에 여러 글 생성
    """
    # 카페 확인
    cafe = db.query(Cafe).filter(Cafe.id == request.cafe_id).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Cafe not found")

    # Gemini API 키 확인
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="Gemini API 키가 설정되지 않았습니다")

    content_generator = ContentGenerator()
    quality_checker = QualityChecker()
    
    created_contents = []
    errors = []

    for i, title in enumerate(request.titles, 1):
        try:
            # 현재 계절 정보
            from datetime import datetime
            current_month = datetime.now().month
            season_map = {
                (3, 4, 5): "봄",
                (6, 7, 8): "여름",
                (9, 10, 11): "가을",
                (12, 1, 2): "겨울"
            }
            season = next((v for k, v in season_map.items() if current_month in k), "가을")

            # 카페 글 형식 프롬프트
            cafe_prompt = f"""네이버 카페 글을 작성해주세요.

제목: {title}
키워드: {request.keyword_text}
현재 시점: {datetime.now().year}년 {current_month}월 ({season})

**카페 글 작성 가이드:**
1. 카페 회원들과 소통하는 친근한 말투
2. 실제 경험과 정보 공유 느낌
3. 질문이나 의견을 유도하는 방식
4. 블로그처럼 과도하게 정보성이 아닌, 편하게 읽히는 스타일
5. 현재 계절({season})과 시점을 반영
6. 800-1200자 분량

**본문을 작성하세요 (제목은 이미 있으므로 본문만!):**
"""

            if request.naver_analysis:
                cafe_prompt += f"\n참고: 인기도 점수 {request.naver_analysis.get('popularity_score', 0)}점\n"

            if request.additional_instructions:
                cafe_prompt += f"\n추가 요청사항: {request.additional_instructions}\n"

            # 콘텐츠 생성
            response = content_generator.model.generate_content(
                cafe_prompt,
                generation_config={
                    "temperature": 0.8,
                    "max_output_tokens": 2000,
                }
            )

            content_text = response.text.strip()

            # 품질 검증
            quality_result = quality_checker.check_quality(
                content=content_text,
                keyword=request.keyword_text
            )

            char_count = len(content_text.replace(" ", "").replace("\n", ""))

            # DB 저장
            db_content = Content(
                cafe_id=request.cafe_id,
                title=title,
                content=content_text,
                content_type=ContentType.GUIDE,
                status=ContentStatus.DRAFT,
                quality_score=quality_result.get("overall_score", 0),
                character_count=char_count,
                keyword_density=quality_result.get("keyword_density", 0),
            )

            db.add(db_content)
            db.commit()
            db.refresh(db_content)

            created_contents.append({
                "id": db_content.id,
                "title": title,
                "character_count": char_count,
                "quality_score": quality_result.get("overall_score", 0)
            })

        except Exception as e:
            errors.append({
                "title": title,
                "error": str(e)
            })

    return {
        "success": True,
        "created_count": len(created_contents),
        "error_count": len(errors),
        "contents": created_contents,
        "errors": errors if errors else None
    }
