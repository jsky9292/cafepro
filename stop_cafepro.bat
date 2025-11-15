@echo off
chcp 65001 >nul
title CafePro 종료 중...

echo.
echo ╔══════════════════════════════════════════╗
echo ║        CafePro 종료 스크립트             ║
echo ╚══════════════════════════════════════════╝
echo.

echo 실행 중인 CafePro 프로세스를 종료합니다...
echo.

:: Python (백엔드) 프로세스 종료
echo [1/2] 백엔드 서버 종료 중...
for /f "tokens=2" %%i in ('netstat -ano ^| findstr :8001 ^| findstr LISTENING') do (
    taskkill /F /PID %%i >nul 2>&1
)

:: Node (프론트엔드) 프로세스 종료
echo [2/2] 프론트엔드 서버 종료 중...
taskkill /F /IM node.exe >nul 2>&1

echo.
echo ✅ CafePro가 종료되었습니다.
echo.
pause
