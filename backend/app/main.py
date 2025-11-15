from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import (
    cafes_router,
    keywords_router,
    contents_router,
    templates_router,
    schedules_router,
)
from app.routers.settings import router as settings_router
from app.routers.keyword_analysis import router as keyword_analysis_router
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# FastAPI 앱 생성
app = FastAPI(
    title="CafePro API",
    description="네이버 카페 콘텐츠 관리 시스템",
    version="1.0.0",
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(cafes_router)
app.include_router(keywords_router)
app.include_router(contents_router)
app.include_router(templates_router)
app.include_router(schedules_router)
app.include_router(settings_router)
app.include_router(keyword_analysis_router)


@app.on_event("startup")
def on_startup():
    """앱 시작 시 실행"""
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")
    logger.info("CafePro API started successfully")


@app.get("/")
def root():
    """루트 엔드포인트"""
    return {
        "message": "CafePro API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health")
def health_check():
    """헬스 체크"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
    )
