from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.config import settings
import os

router = APIRouter(prefix="/settings", tags=["Settings"])


class GeminiSettingsUpdate(BaseModel):
    """Gemini 설정 업데이트 모델"""
    gemini_api_key: str


class NaverSettingsUpdate(BaseModel):
    """네이버 설정 업데이트 모델"""
    naver_client_id: str
    naver_client_secret: str


@router.post("/api-key/gemini")
def update_gemini_api_key(data: GeminiSettingsUpdate):
    """Gemini API 키 업데이트"""
    try:
        # .env 파일 경로
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")

        # .env 파일 읽기
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # API 키 업데이트
        for i, line in enumerate(lines):
            if line.startswith("GEMINI_API_KEY="):
                lines[i] = f"GEMINI_API_KEY={data.gemini_api_key}\n"
                break

        # 업데이트된 내용 저장
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)

        # settings 객체 업데이트 (메모리 상)
        settings.GEMINI_API_KEY = data.gemini_api_key

        return {
            "success": True,
            "message": "Gemini API 키가 성공적으로 업데이트되었습니다."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api-key/naver")
def update_naver_api_key(data: NaverSettingsUpdate):
    """네이버 API 키 업데이트"""
    try:
        # .env 파일 경로
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")

        # .env 파일 읽기
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # API 키 업데이트
        for i, line in enumerate(lines):
            if line.startswith("NAVER_CLIENT_ID="):
                lines[i] = f"NAVER_CLIENT_ID={data.naver_client_id}\n"
            elif line.startswith("NAVER_CLIENT_SECRET="):
                lines[i] = f"NAVER_CLIENT_SECRET={data.naver_client_secret}\n"

        # 업데이트된 내용 저장
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)

        # settings 객체 업데이트 (메모리 상)
        settings.NAVER_CLIENT_ID = data.naver_client_id
        settings.NAVER_CLIENT_SECRET = data.naver_client_secret

        return {
            "success": True,
            "message": "네이버 API 키가 성공적으로 업데이트되었습니다."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 이전 버전 호환성 유지
@router.post("/api-key")
def update_api_key_legacy(data: GeminiSettingsUpdate):
    """Gemini API 키 업데이트 (이전 버전 호환)"""
    return update_gemini_api_key(data)


@router.get("/api-key/status")
def check_api_key_status():
    """API 키 설정 상태 확인"""
    gemini_has_key = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "" and settings.GEMINI_API_KEY != "your-gemini-api-key-here"
    naver_has_key = (
        settings.NAVER_CLIENT_ID and settings.NAVER_CLIENT_ID != "" and settings.NAVER_CLIENT_ID != "your-naver-client-id-here"
        and settings.NAVER_CLIENT_SECRET and settings.NAVER_CLIENT_SECRET != "" and settings.NAVER_CLIENT_SECRET != "your-naver-client-secret-here"
    )

    return {
        "gemini": {
            "configured": gemini_has_key,
            "model": settings.GEMINI_MODEL,
            "key_preview": settings.GEMINI_API_KEY[:10] + "..." if gemini_has_key else None
        },
        "naver": {
            "configured": naver_has_key,
            "client_id_preview": settings.NAVER_CLIENT_ID[:10] + "..." if naver_has_key else None
        },
        # 이전 버전 호환
        "configured": gemini_has_key,
        "model": settings.GEMINI_MODEL,
        "key_preview": settings.GEMINI_API_KEY[:10] + "..." if gemini_has_key else None
    }
