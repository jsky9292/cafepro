# 🚀 CafePro 빠른 시작 가이드

## 1️⃣ 사전 준비

### 필수 항목
- ✅ Python 3.11 이상 설치
- ✅ Node.js 18 이상 설치
- ✅ OpenAI API 키 준비 (https://platform.openai.com/api-keys)

---

## 2️⃣ Backend 실행 (필수)

### Windows
```cmd
cd backend

# 가상환경 생성
python -m venv venv

# 가상환경 활성화
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# ⚠️ 중요: .env 파일 열어서 OpenAI API 키 입력!
# backend\.env 파일을 메모장으로 열기
notepad .env

# OPENAI_API_KEY=sk-your-key-here 를 실제 키로 변경

# 서버 실행
python -m app.main
```

### Mac/Linux
```bash
cd backend

# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# ⚠️ .env 파일 편집
nano .env
# OPENAI_API_KEY를 실제 키로 변경 후 저장

# 서버 실행
python -m app.main
```

**✅ Backend 실행 확인**
- 브라우저에서 http://localhost:8000 접속
- "CafePro API" 메시지가 보이면 성공!
- http://localhost:8000/docs 에서 API 문서 확인

---

## 3️⃣ Frontend 실행 (새 터미널)

Backend는 실행된 상태로 두고, **새 터미널을 열어서** 실행하세요.

### Windows
```cmd
cd frontend

# 의존성 설치 (최초 1회만)
npm install

# 개발 서버 실행
npm run dev
```

### Mac/Linux
```bash
cd frontend

# 의존성 설치 (최초 1회만)
npm install

# 개발 서버 실행
npm run dev
```

**✅ Frontend 실행 확인**
- 브라우저에서 http://localhost:3000 접속
- CafePro 웹 화면이 보이면 성공!

---

## 4️⃣ 첫 콘텐츠 생성하기

### Step 1: 카페 생성
1. 왼쪽 사이드바에서 "대시보드" 클릭
2. 화면 지시에 따라 첫 카페 생성

### Step 2: 키워드 추가
1. "키워드 관리" 메뉴 클릭
2. "키워드 추가" 버튼 클릭
3. 키워드 10-20개 추가
   - 예: "에어컨 설치", "에어컨 가격", "시스템 에어컨" 등

### Step 3: 콘텐츠 생성
1. "콘텐츠 생성" 메뉴 클릭
2. 카페 선택
3. 키워드 선택 (또는 자동 선택)
4. 콘텐츠 타입 선택
5. "콘텐츠 생성" 버튼 클릭
6. 10-20초 대기
7. 생성된 콘텐츠 확인 및 복사

### Step 4: 콘텐츠 확인
1. "콘텐츠 관리" 메뉴에서 생성된 콘텐츠 확인
2. 품질 점수 확인
3. 네이버 카페에 수동으로 복사/붙여넣기

---

## ⚠️ 문제 해결

### Backend가 실행 안 될 때
```bash
# OpenAI API 키를 확인하세요
# backend\.env 파일에서
OPENAI_API_KEY=sk-proj-xxxxx  # 실제 키로 변경했나요?

# Python 버전 확인
python --version  # 3.11 이상이어야 합니다

# 의존성 재설치
pip install --upgrade -r requirements.txt
```

### Frontend가 실행 안 될 때
```bash
# Node.js 버전 확인
node --version  # 18 이상이어야 합니다

# 의존성 재설치
rm -rf node_modules package-lock.json  # Windows: rmdir /s node_modules
npm install

# 캐시 삭제 후 재실행
npm run dev
```

### 포트가 이미 사용 중일 때
- Backend (8000): 다른 프로그램이 8000 포트를 사용 중입니다
- Frontend (3000): 다른 프로그램이 3000 포트를 사용 중입니다
- 해당 프로그램을 종료하거나 포트를 변경하세요

---

## 📊 비용 안내

**OpenAI API 사용 비용**
- GPT-4 Turbo: 글 1개당 약 100-200원
- 하루 20개 생성 시: 약 2,000-4,000원
- 월 600개 생성 시: 약 60,000-120,000원

**절약 팁**
- 품질 좋은 콘텐츠만 생성 (80점 이상)
- 템플릿을 활용하여 효율적으로 생성
- 키워드를 잘 관리하여 중복 생성 방지

---

## 📚 더 알아보기

- **전체 문서**: README.md
- **API 문서**: http://localhost:8000/docs
- **프로젝트 구조**: README.md의 "프로젝트 구조" 섹션

---

## 🎯 다음 단계

1. ✅ Backend 실행
2. ✅ Frontend 실행
3. ✅ 첫 카페 생성
4. ✅ 키워드 10개 추가
5. ✅ 첫 콘텐츠 생성
6. 🔄 콘텐츠 관리 및 개선
7. 📈 통계 분석으로 성과 확인

**성공을 기원합니다! 🚀**
