# CafePro - 네이버 카페 콘텐츠 관리 시스템

AI 기반 콘텐츠 생성 및 관리를 위한 완전한 웹 애플리케이션입니다.

## 주요 기능

### 1. GPT 기반 콘텐츠 자동 생성
- 키워드 기반 고품질 콘텐츠 생성
- 5가지 템플릿 지원 (가이드형, 후기형, 비교형, Q&A, 뉴스)
- 품질 자동 검증 시스템 (80점 기준)
- 글자수, 키워드 밀도, 가독성 자동 체크

### 2. 콘텐츠 관리 대시보드
- 생성된 콘텐츠 목록 조회 및 필터링
- 상태 관리 (초안, 준비, 발행됨, 보관)
- 품질 점수 및 성과 지표 확인
- 콘텐츠 수정 및 삭제

### 3. 키워드 관리
- 키워드 타입별 분류 (핵심, 롱테일, 계절성, 트렌드)
- 우선순위 기반 자동 선택
- 사용 빈도 추적
- 검색량 및 경쟁도 관리

### 4. 스케줄 관리
- 콘텐츠 발행 일정 등록
- 수동/자동 스케줄 관리
- 스케줄 상태 추적

### 5. 통계 및 분석
- 콘텐츠 상태/타입 분포 차트
- 키워드 사용 통계
- 평균 품질 점수
- 조회수 추적

## 기술 스택

### Backend
- **FastAPI** - 고성능 Python 웹 프레임워크
- **SQLAlchemy** - ORM
- **SQLite** - 데이터베이스
- **OpenAI API** - GPT-4 기반 콘텐츠 생성
- **Pydantic** - 데이터 검증

### Frontend
- **React 18** - UI 라이브러리
- **TypeScript** - 타입 안정성
- **Vite** - 빌드 도구
- **TailwindCSS** - 스타일링
- **React Query** - 데이터 페칭
- **Recharts** - 차트 라이브러리
- **React Router** - 라우팅

## 설치 방법

### 사전 요구사항
- Python 3.11 이상
- Node.js 18 이상
- OpenAI API 키

### 1. 저장소 클론
```bash
cd cafepro
```

### 2. Backend 설정

```bash
cd backend

# 가상환경 생성
python -m venv venv

# 가상환경 활성화 (Windows)
venv\Scripts\activate

# 가상환경 활성화 (Mac/Linux)
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
copy .env.example .env
# .env 파일을 열어 OPENAI_API_KEY를 입력하세요
```

### 3. Frontend 설정

```bash
cd ../frontend

# 의존성 설치
npm install

# 환경변수 설정 (선택사항)
# .env 파일 생성
echo VITE_API_URL=http://localhost:8000 > .env
```

## 실행 방법

### Backend 서버 실행

```bash
cd backend

# 가상환경 활성화 (Windows)
venv\Scripts\activate

# 서버 실행
python -m app.main

# 또는
uvicorn app.main:app --reload
```

Backend API: http://localhost:8000
API 문서: http://localhost:8000/docs1

### Frontend 서버 실행

```bash
cd frontend

# 개발 서버 실행
npm run dev
```

Frontend 앱: http://localhost:3000

## 사용 방법

### 1. 카페 생성
1. 대시보드에서 먼저 카페를 생성해주세요
2. 카페명, 설명, 카테고리 등을 입력합니다

### 2. 키워드 추가
1. "키워드 관리" 메뉴로 이동
2. "키워드 추가" 버튼 클릭
3. 키워드, 타입, 우선순위 등을 입력
4. 여러 개의 키워드를 추가하세요 (권장: 50-200개)

### 3. 콘텐츠 생성
1. "콘텐츠 생성" 메뉴로 이동
2. 카페 선택
3. 키워드 선택 (또는 자동 선택)
4. 콘텐츠 타입 선택
5. "콘텐츠 생성" 버튼 클릭
6. 생성된 콘텐츠 확인 및 복사

### 4. 콘텐츠 관리
1. "콘텐츠 관리" 메뉴에서 생성된 콘텐츠 확인
2. 상태 필터링 및 검색
3. 콘텐츠 상세보기 및 상태 변경
4. 수동으로 네이버 카페에 복사/붙여넣기

### 5. 스케줄 관리
1. "스케줄 관리" 메뉴로 이동
2. 발행 준비된 콘텐츠 선택
3. 발행 일시 지정
4. 스케줄 등록

### 6. 통계 확인
1. "통계 분석" 메뉴에서 성과 확인
2. 콘텐츠 분포, 품질 점수 등 분석
3. 키워드 사용 현황 파악

## API 엔드포인트

### Cafes
- `GET /cafes/` - 카페 목록
- `POST /cafes/` - 카페 생성
- `GET /cafes/{id}` - 카페 상세
- `PUT /cafes/{id}` - 카페 수정
- `DELETE /cafes/{id}` - 카페 삭제

### Keywords
- `GET /keywords/` - 키워드 목록
- `POST /keywords/` - 키워드 생성
- `GET /keywords/cafe/{cafe_id}/stats` - 키워드 통계
- `GET /keywords/cafe/{cafe_id}/next` - 다음 키워드 선택

### Contents
- `GET /contents/` - 콘텐츠 목록
- `POST /contents/generate` - AI 콘텐츠 생성 ⭐
- `GET /contents/{id}` - 콘텐츠 상세
- `PUT /contents/{id}` - 콘텐츠 수정
- `GET /contents/cafe/{cafe_id}/stats` - 콘텐츠 통계

### Templates
- `GET /templates/defaults` - 기본 템플릿 목록
- `GET /templates/` - 커스텀 템플릿 목록

### Schedules
- `GET /schedules/` - 스케줄 목록
- `POST /schedules/` - 스케줄 생성
- `GET /schedules/upcoming` - 다가오는 스케줄

## 프로젝트 구조

```
cafepro/
├── backend/                  # FastAPI 백엔드
│   ├── app/
│   │   ├── main.py          # 메인 애플리케이션
│   │   ├── config.py        # 설정
│   │   ├── database.py      # DB 연결
│   │   ├── models/          # SQLAlchemy 모델
│   │   ├── schemas/         # Pydantic 스키마
│   │   ├── routers/         # API 라우터
│   │   └── services/        # 비즈니스 로직
│   │       ├── content_generator.py   # GPT 콘텐츠 생성
│   │       ├── quality_checker.py     # 품질 검증
│   │       ├── template_engine.py     # 템플릿 엔진
│   │       └── keyword_manager.py     # 키워드 관리
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                 # React 프론트엔드
│   ├── src/
│   │   ├── pages/           # 페이지 컴포넌트
│   │   ├── components/      # 재사용 컴포넌트
│   │   ├── services/        # API 클라이언트
│   │   ├── types/           # TypeScript 타입
│   │   ├── App.tsx          # 메인 앱
│   │   └── main.tsx         # 진입점
│   ├── package.json
│   └── vite.config.ts
│
└── README.md                # 이 파일
```

## 환경변수

### Backend (.env)
```env
# OpenAI API
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Database
DATABASE_URL=sqlite:///./cafepro.db

# Server
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Content Generation
MAX_CONTENT_LENGTH=2000
MIN_CONTENT_LENGTH=500
KEYWORD_DENSITY_MIN=2.0
KEYWORD_DENSITY_MAX=5.0
QUALITY_THRESHOLD=80
```

### Frontend (.env - 선택사항)
```env
VITE_API_URL=http://localhost:8000
```

## 품질 검증 기준

생성된 콘텐츠는 다음 기준으로 자동 검증됩니다:

- **길이**: 500-2,000자 (20점)
- **키워드 밀도**: 2-5% (20점)
- **가독성**: 문장 길이, 단락 구분 (20점)
- **구조**: 소제목, 번호 매기기 (20점)
- **스팸 체크**: 전화번호, 과도한 URL 감지 (20점)

**총점 80점 이상**: 자동으로 "발행 준비" 상태
**총점 80점 미만**: "초안" 상태로 저장

## 주의사항

⚠️ **중요**: 이 시스템은 **콘텐츠 생성 및 관리 도구**입니다.

- 자동 포스팅 기능은 포함되어 있지 않습니다
- 생성된 콘텐츠는 수동으로 복사하여 카페에 게시해야 합니다
- 네이버 카페 이용약관을 준수하여 사용하세요
- OpenAI API 사용 비용이 발생합니다 (글 1개당 약 100-200원)

## 개발 가이드

### 새로운 템플릿 추가
`backend/app/services/template_engine.py`의 `DEFAULT_TEMPLATES`에 추가하세요.

### 새로운 품질 검증 항목 추가
`backend/app/services/quality_checker.py`의 `check_quality` 메서드를 수정하세요.

### 새로운 페이지 추가
1. `frontend/src/pages/`에 새 컴포넌트 생성
2. `frontend/src/App.tsx`에 라우트 추가

## 라이선스

MIT License

## 문의 및 지원

이슈가 있거나 기능 요청이 있으시면 GitHub Issues를 이용해주세요.

---

**Built with ❤️ using FastAPI, React, and GPT-4**
