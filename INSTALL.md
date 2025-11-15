# CafePro 설치 가이드

## 📋 시스템 요구사항

- **Windows 10/11** (64비트)
- **Python 3.11** 이상
- **Node.js 18** 이상
- **4GB RAM** 이상
- **10GB 디스크 공간**

---

## 🚀 설치 방법

### 1단계: 프로그램 다운로드

1. CafePro 폴더를 원하는 위치에 복사합니다 (예: `C:\CafePro`)
2. 압축 파일인 경우 압축을 해제합니다

### 2단계: Python 가상환경 설치

```cmd
cd C:\CafePro\backend
python -m venv venv
```

### 3단계: 백엔드 의존성 설치

```cmd
venv\Scripts\activate
pip install -r requirements.txt
```

### 4단계: 프론트엔드 의존성 설치

```cmd
cd ..\frontend
npm install
```

### 5단계: 환경 설정 파일 설정

`backend\.env` 파일을 열어서 API 키를 입력합니다:

```env
# Google Gemini API Key (필수)
GEMINI_API_KEY=여기에_당신의_API_KEY_입력

# Naver Search API (선택)
NAVER_CLIENT_ID=여기에_당신의_CLIENT_ID_입력
NAVER_CLIENT_SECRET=여기에_당신의_CLIENT_SECRET_입력
```

**API 키 발급 방법:**
- Gemini API: https://ai.google.dev/
- Naver Search API: https://developers.naver.com/

---

## ▶️ 프로그램 실행

### 방법 1: 간편 실행 스크립트 (권장)

1. `start_cafepro.bat` 파일을 더블클릭합니다
2. 백엔드와 프론트엔드가 자동으로 시작됩니다
3. 브라우저에서 http://localhost:3000 접속

### 방법 2: 수동 실행

**터미널 1 - 백엔드:**
```cmd
cd C:\CafePro\backend
venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

**터미널 2 - 프론트엔드:**
```cmd
cd C:\CafePro\frontend
npm run dev
```

---

## 🛑 프로그램 종료

- `start_cafepro.bat`으로 실행한 경우: 터미널 창을 닫습니다
- 수동 실행한 경우: 각 터미널에서 `Ctrl+C` 누릅니다

---

## ⚙️ 설정 변경

### 글자수 제한 변경

`backend\.env` 파일에서:
```env
MAX_CONTENT_LENGTH=800  # 최대 글자수
MIN_CONTENT_LENGTH=200  # 최소 글자수
```

### 서버 포트 변경

`backend\.env` 파일에서:
```env
API_PORT=8001  # 백엔드 포트
```

`frontend\.env` 파일을 생성하고:
```env
VITE_API_URL=http://localhost:8001
```

---

## 🔧 문제 해결

### 포트 충돌 오류
```
Error: Address already in use
```
**해결:**
1. 작업 관리자에서 Python 프로세스 종료
2. `netstat -ano | findstr :8001`로 포트 사용 확인
3. 해당 PID 종료: `taskkill /F /PID [번호]`

### Python 모듈 오류
```
ModuleNotFoundError: No module named 'xxx'
```
**해결:**
```cmd
cd C:\CafePro\backend
venv\Scripts\activate
pip install -r requirements.txt
```

### Node 모듈 오류
```
Cannot find module 'xxx'
```
**해결:**
```cmd
cd C:\CafePro\frontend
rm -rf node_modules
npm install
```

---

## 📞 지원

문제가 발생하면:
1. `backend\logs\` 폴더의 로그 파일 확인
2. 백엔드/프론트엔드 터미널의 오류 메시지 확인
3. README.md 파일의 FAQ 섹션 참조

---

## 📝 주요 기능

- ✅ 200-800자 카페 스타일 글 자동 생성
- ✅ 키워드 기반 콘텐츠 생성
- ✅ 네이버 검색 트렌드 분석
- ✅ 여러 카페 관리
- ✅ 콘텐츠 스케줄링

---

**제작일:** 2025-11-15
**버전:** 1.0
