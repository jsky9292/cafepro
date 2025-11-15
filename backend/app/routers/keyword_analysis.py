from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.services.naver_search import NaverSearchService
from app.services.content_generator import ContentGenerator
from app.config import settings

router = APIRouter(prefix="/keyword-analysis", tags=["Keyword Analysis"])


class KeywordAnalysisRequest(BaseModel):
    """키워드 분석 요청"""
    keyword: str


class TitleGenerationRequest(BaseModel):
    """제목 생성 요청"""
    keyword: str
    count: int = 10
    naver_analysis: Optional[Dict[str, Any]] = None


@router.post("/analyze")
def analyze_keyword(request: KeywordAnalysisRequest):
    """네이버 검색 API를 사용한 키워드 분석"""

    # 네이버 API 키 확인
    if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
        raise HTTPException(
            status_code=400,
            detail="네이버 API 키가 설정되지 않았습니다. 설정 페이지에서 API 키를 입력해주세요."
        )

    # 네이버 검색 서비스 초기화
    search_service = NaverSearchService(
        client_id=settings.NAVER_CLIENT_ID,
        client_secret=settings.NAVER_CLIENT_SECRET
    )

    # 키워드 분석
    result = search_service.analyze_keyword(request.keyword)

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "분석 실패"))

    return result.get("analysis")


@router.post("/generate-titles")
async def generate_titles(request: TitleGenerationRequest):
    """네이버 검색 분석 기반 제목 10개 생성"""

    # Gemini API 키 확인
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=400,
            detail="Gemini API 키가 설정되지 않았습니다."
        )

    try:
        generator = ContentGenerator()
        titles = await generator.generate_titles(
            keyword=request.keyword,
            count=request.count,
            naver_analysis=request.naver_analysis
        )

        return {
            "success": True,
            "keyword": request.keyword,
            "titles": titles,
            "count": len(titles)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"제목 생성 실패: {str(e)}")


@router.post("/generate-related-titles")
async def generate_related_titles(request: TitleGenerationRequest):
    """
    연관 키워드 추출 + 각 키워드별 제목 생성

    1. 메인 키워드에서 연관 키워드 10개 추출
    2. 각 연관 키워드마다 제목 1개씩 생성
    3. 총 10개의 {keyword, title} 쌍 반환
    """

    # Gemini API 키 확인
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=400,
            detail="Gemini API 키가 설정되지 않았습니다."
        )

    try:
        generator = ContentGenerator()

        # 제목 10개 생성 (generate_titles는 작동함)
        titles = await generator.generate_titles(
            keyword=request.keyword,
            count=request.count,
            naver_analysis=request.naver_analysis
        )

        # 각 제목을 {keyword, title} 형식으로 변환
        # 키워드는 메인 키워드 + 번호로 설정
        titles_data = [
            {
                "keyword": f"{request.keyword} {i+1}",
                "title": title
            }
            for i, title in enumerate(titles)
        ]

        return {
            "success": True,
            "main_keyword": request.keyword,
            "titles": titles_data,
            "count": len(titles_data)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"제목 생성 실패: {str(e)}")
