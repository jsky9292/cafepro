@echo off
chcp 65001 >nul
title CafePro 시작 중...

echo.
echo ╔══════════════════════════════════════════╗
echo ║        CafePro 자동 실행 스크립트        ║
echo ╚══════════════════════════════════════════╝
echo.

:: 현재 디렉토리 확인
cd /d "%~dp0"

:: 백엔드 서버 시작
echo [1/2] 백엔드 서버 시작 중...
start "CafePro Backend" cmd /k "cd backend && venv\Scripts\activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"
timeout /t 5 /nobreak >nul

:: 프론트엔드 서버 시작
echo [2/2] 프론트엔드 서버 시작 중...
start "CafePro Frontend" cmd /k "cd frontend && npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo ✅ CafePro가 시작되었습니다!
echo.
echo 📌 접속 주소: http://localhost:3000
echo 📌 백엔드 API: http://localhost:8001
echo.
echo 💡 브라우저가 자동으로 열리지 않으면 위 주소를 직접 입력하세요.
echo.
echo ⚠️  종료하려면 열린 터미널 창들을 모두 닫으세요.
echo.
pause
