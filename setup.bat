@echo off
chcp 65001 >nul
title CafePro 설치

echo.
echo ╔══════════════════════════════════════════╗
echo ║          CafePro 설치 스크립트           ║
echo ╚══════════════════════════════════════════╝
echo.
echo 이 스크립트는 CafePro를 자동으로 설치합니다.
echo.
pause

:: 현재 디렉토리 확인
cd /d "%~dp0"

:: Python 체크
echo [1/5] Python 확인 중...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python이 설치되어 있지 않습니다!
    echo.
    echo Python 3.11 이상을 다운로드하세요:
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python 확인 완료
echo.

:: Node.js 체크
echo [2/5] Node.js 확인 중...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js가 설치되어 있지 않습니다!
    echo.
    echo Node.js 18 이상을 다운로드하세요:
    echo https://nodejs.org/
    pause
    exit /b 1
)
echo ✅ Node.js 확인 완료
echo.

:: 백엔드 가상환경 생성
echo [3/5] 백엔드 가상환경 생성 중...
cd backend
if not exist venv (
    python -m venv venv
    echo ✅ 가상환경 생성 완료
) else (
    echo ✅ 가상환경이 이미 존재합니다
)
echo.

:: 백엔드 의존성 설치
echo [4/5] 백엔드 패키지 설치 중...
call venv\Scripts\activate
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ 백엔드 패키지 설치 실패!
    pause
    exit /b 1
)
echo ✅ 백엔드 패키지 설치 완료
echo.

:: 프론트엔드 의존성 설치
echo [5/5] 프론트엔드 패키지 설치 중...
cd ..\frontend
call npm install
if %errorlevel% neq 0 (
    echo ❌ 프론트엔드 패키지 설치 실패!
    pause
    exit /b 1
)
echo ✅ 프론트엔드 패키지 설치 완료
echo.

cd ..

echo.
echo ╔══════════════════════════════════════════╗
echo ║          설치가 완료되었습니다!          ║
echo ╚══════════════════════════════════════════╝
echo.
echo 다음 단계:
echo 1. backend\.env 파일을 열어 API 키를 입력하세요
echo 2. start_cafepro.bat 파일을 실행하세요
echo.
pause
