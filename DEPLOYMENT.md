# CafePro 웹 배포 가이드

## 🚀 온라인 배포 옵션

### 옵션 1: Railway (추천 - 가장 쉬움)

1. **Railway 계정 생성**
   - https://railway.app 접속
   - GitHub 계정으로 로그인

2. **새 프로젝트 생성**
   - "New Project" 클릭
   - "Deploy from GitHub repo" 선택
   - `jsky9292/cafepro` 선택

3. **환경 변수 설정**
   Railway 대시보드에서 Variables 탭:
   ```
   GEMINI_API_KEY=your_api_key_here
   NAVER_CLIENT_ID=your_client_id_here
   NAVER_CLIENT_SECRET=your_client_secret_here
   PORT=8001
   ```

4. **배포 완료!**
   - Railway가 자동으로 빌드 & 배포
   - 제공된 URL로 접속 가능

---

### 옵션 2: Render (무료 + 안정적)

1. **Render 계정 생성**
   - https://render.com 접속
   - GitHub 계정으로 로그인

2. **Blueprint에서 배포**
   - "New" → "Blueprint" 클릭
   - `jsky9292/cafepro` 선택
   - `render.yaml` 파일 자동 인식

3. **환경 변수 설정**
   Backend 서비스:
   ```
   GEMINI_API_KEY=your_api_key_here
   NAVER_CLIENT_ID=your_client_id_here
   NAVER_CLIENT_SECRET=your_client_secret_here
   ```

4. **배포 시작**
   - "Create New Resources" 클릭
   - 5-10분 후 배포 완료

---

### 옵션 3: Vercel (프론트엔드) + Railway (백엔드)

**백엔드 (Railway):**
1. Railway에 백엔드만 배포
2. 백엔드 URL 복사 (예: `https://cafepro-backend.railway.app`)

**프론트엔드 (Vercel):**
1. https://vercel.com 접속
2. "Import Project" → GitHub repo 선택
3. Build Settings:
   - Framework: Vite
   - Root Directory: `frontend`
   - Build Command: `npm run build`
   - Output Directory: `dist`
4. Environment Variables:
   ```
   VITE_API_URL=https://cafepro-backend.railway.app
   ```

---

## 🔧 배포 전 체크리스트

### 1. 프론트엔드 API URL 수정

`frontend/src/services/api.ts` 확인:
```typescript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';
```

### 2. CORS 설정 확인

`backend/.env`:
```env
CORS_ORIGINS=*  # 또는 실제 프론트엔드 URL
```

### 3. 데이터베이스

- SQLite는 파일 기반이라 클라우드에서 재시작 시 초기화될 수 있음
- 영구 저장이 필요하면:
  - Railway: Persistent Volume 사용
  - Render: Persistent Disk 추가
  - 또는 PostgreSQL/MySQL로 전환

---

## 📋 무료 플랫폼 제한사항

| 플랫폼 | 무료 제한 | 권장 사용 |
|--------|-----------|-----------|
| **Railway** | $5 credit/월 | 소규모 테스트 |
| **Render** | 750시간/월 | 개인 프로젝트 |
| **Vercel** | 무제한 (Fair Use) | 프론트엔드 |

---

## 🌐 배포 후 접속

배포 완료 후:
1. 제공된 URL 접속 (예: https://cafepro.railway.app)
2. API 키 설정은 환경 변수에서 자동 적용
3. 카페 추가 → 키워드 입력 → 콘텐츠 생성!

---

## ⚠️ 문제 해결

### 1. "500 Internal Server Error"
- 환경 변수 확인 (API 키가 제대로 설정되었는지)
- 백엔드 로그 확인

### 2. "Cannot connect to backend"
- CORS 설정 확인
- 프론트엔드의 API URL이 올바른지 확인

### 3. "Database locked"
- SQLite 동시성 문제
- PostgreSQL로 전환 권장

---

## 💡 빠른 배포 (Railway)

```bash
# Railway CLI 설치
npm install -g @railway/cli

# 로그인
railway login

# 프로젝트 연결
railway link

# 환경 변수 설정
railway variables set GEMINI_API_KEY=your_key_here

# 배포
railway up
```

---

## 📞 지원

배포 중 문제가 발생하면:
1. 플랫폼의 로그 확인
2. GitHub Issues에 질문
3. README.md의 문제 해결 섹션 참조
