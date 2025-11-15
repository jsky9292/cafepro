# CafePro SEO 전략 강화 구현 완료 보고서

## 📋 구현 개요

사용자 요청사항에 따라 CafePro 시스템에 **SEO 전략 강화 기능**을 구현했습니다.

### 주요 요청사항
1. ✅ **시간대별 스마트 스케줄링** - 피크 타임 기반 자동 발행 시간 최적화
2. ✅ **키워드 우선순위 자동화** - 가중치 기반 자동 키워드 선택
3. ✅ **다양한 콘텐츠 템플릿** - 15가지 템플릿으로 확장 (기존 5개 → 15개)
4. ✅ **카페별 맞춤 전략** - HVAC/무역 카페에 최적화된 콘텐츠
5. ✅ **이미지 생성 통합** - Gemini 2.5 Flash를 사용한 이미지 생성 (사용자 명시적 요청)

---

## 🎯 구현된 핵심 기능

### 1. 고급 템플릿 엔진 (15가지 템플릿)

**파일**: `backend/app/services/advanced_template_engine.py`

#### 템플릿 리스트
| 번호 | 템플릿 타입 | 설명 | 가중치 | 최적 시간대 |
|------|------------|------|--------|------------|
| 1 | price_info | 가격/시세 정보형 | 10 | 09:00, 12:00, 18:00 |
| 2 | troubleshooting | 문제해결 가이드 | 9 | 08:00, 14:00, 19:00 |
| 3 | seasonal | 계절별 추천 | 8 | 10:00, 15:00, 20:00 |
| 4 | realtime_news | 실시간 이슈/뉴스 | 9 | 08:00, 12:00, 18:00 |
| 5 | beginner_faq | 초보자 FAQ (5문답) | 7 | 10:00, 14:00, 19:00 |
| 6 | expert_tips | 전문가 팁 (5가지) | 8 | 09:00, 12:00, 18:00 |
| 7 | checklist | 체크리스트형 | 7 | 08:00, 12:00, 17:00 |
| 8 | terminology | 용어 설명 (5개) | 6 | 10:00, 14:00, 19:00 |
| 9 | case_study | 실제 사례 분석 | 8 | 11:00, 15:00, 19:00 |
| 10 | detailed_review | 상세 리뷰 | 9 | 10:00, 14:00, 20:00 |
| 11 | vendor_intro | 업체 선택 가이드 | 7 | 09:00, 13:00, 18:00 |
| 12 | monthly_report | 월간 트렌드 리포트 | 8 | 09:00, 12:00, 18:00 |
| 13 | cost_saving | 비용 절감 가이드 | 9 | 09:00, 12:00, 19:00 |
| 14 | versus | 비교 분석 (A vs B) | 10 | 10:00, 14:00, 19:00 |
| 15 | market_rate | 시세/환율 정보 (무역용) | 10 | 09:00, 12:00, 15:00 |

#### 카페 카테고리별 최적화
- **HVAC 카페**: price_info, troubleshooting, seasonal, beginner_faq, cost_saving, versus, checklist
- **무역 카페**: market_rate, realtime_news, expert_tips, case_study, monthly_report, vendor_intro

#### 주요 메서드
```python
# 시간 기반 템플릿 선택
template = advanced_engine.get_template_by_time(current_hour=12)

# 가중치 기반 확률적 선택
template = advanced_engine.get_template_by_weight(cafe_category="hvac")

# 카페별 최적화 템플릿 목록
templates = advanced_engine.get_cafe_optimized_templates("hvac")

# 일일 콘텐츠 계획 (20개 포스트 시간대별 분배)
plan = advanced_engine.create_content_plan(cafe_category="hvac", daily_count=20)
```

---

### 2. 스마트 스케줄러

**파일**: `backend/app/services/smart_scheduler.py`

#### 피크 타임 정의
| 시간 | 가중치 | 이유 |
|------|--------|------|
| 08:00 | 7 | 출근 시간대 - 모바일 체크 |
| 12:00 | **10** | 점심 시간대 - **최고 트래픽** |
| 14:00 | 6 | 오후 업무 중 휴식 |
| 18:00 | 8 | 퇴근 시작 시간대 |
| 19:00 | 9 | 저녁 시간대 - 활발한 활동 |
| 21:00 | 7 | 저녁 여가 시간 |
| 23:00 | 5 | 취침 전 확인 |

#### 주요 기능
1. **최적 발행 시간 자동 계산**
   - 피크 타임 우선 배치
   - 일일 20개 포스트 시간대별 자동 분배

2. **일일/주간 스케줄 생성**
   - 템플릿 다양성 보장
   - 키워드 자동 순환
   - DB 저장 및 관리

3. **콘텐츠 다양성 분석**
   - 템플릿 타입 분포 분석
   - 키워드 사용 패턴 분석
   - 다양성 점수 산출 (0-100점)

#### 사용 예시
```python
scheduler = SmartScheduler(db)

# 다음 최적 발행 시간 추천
next_time = scheduler.get_next_optimal_posting_time(cafe_id=1)

# 일일 스케줄 생성 (20개 포스트)
daily_plan = scheduler.create_daily_schedule(cafe_id=1, date=datetime.now(), post_count=20)

# 주간 스케줄 자동 생성
weekly_plan = scheduler.create_weekly_schedule(cafe_id=1, start_date=datetime.now(), posts_per_day=20)

# 콘텐츠 다양성 분석 (최근 7일)
diversity = scheduler.analyze_content_diversity(cafe_id=1, days=7)
```

---

### 3. 이미지 생성 서비스

**파일**: `backend/app/services/image_generator.py`

#### 기능
- **Gemini 2.5 Flash API** 연동 (사용자 명시적 요청)
- 콘텐츠 주제에 맞는 이미지 프롬프트 자동 생성
- 템플릿 타입별 이미지 스타일 최적화
- Unsplash API 플레이스홀더 지원 (폴백)

#### 템플릿별 이미지 스타일
| 템플릿 | 이미지 스타일 |
|--------|--------------|
| price_info | 깔끔한 인포그래픽, 가격표, 차트 |
| troubleshooting | 문제 해결 단계 일러스트 |
| seasonal | 계절감 있는 따뜻한 이미지 |
| realtime_news | 긴급 뉴스 스타일, 눈길 끄는 디자인 |
| expert_tips | 전문적이고 신뢰감 있는 이미지 |
| versus | 비교 이미지 (A vs B 스타일) |

#### 사용 방법
```python
image_gen = ImageGenerator(api_key="your-google-ai-key")

# 단일 이미지 생성
result = image_gen.generate_image(
    keyword="에어컨 설치",
    content_title="2024년 에어컨 설치 완벽 가이드",
    template_type="guide"
)

# 다중 이미지 생성 (최대 3개)
results = image_gen.generate_multiple_images(
    keyword="에어컨 설치",
    content_title="에어컨 설치 가이드",
    count=2
)
```

---

## 🔌 새로운 API 엔드포인트

### 콘텐츠 관련

#### 1. 콘텐츠 생성 (고급 템플릿 적용)
```http
POST /contents/generate
Content-Type: application/json

{
  "cafe_id": 1,
  "keyword_id": 5,
  "template_type": "price_info",      # 선택적 (없으면 자동)
  "auto_select_template": true,       # 시간/카테고리 기반 자동 선택
  "additional_instructions": "..."
}
```

#### 2. 템플릿 목록 조회
```http
GET /contents/templates/available?cafe_category=hvac
```

#### 3. 템플릿 추천
```http
GET /contents/templates/recommend?cafe_category=hvac&current_hour=12
```

#### 4. 콘텐츠 계획 조회
```http
GET /contents/cafe/{cafe_id}/content-plan?daily_count=20
```

### 스케줄러 관련

#### 5. 최적 발행 시간 조회
```http
GET /schedules/smart/optimal-times?start_hour=8&end_hour=23&count=20
```

#### 6. 다음 최적 시간 추천
```http
GET /schedules/smart/cafe/{cafe_id}/next-optimal-time
```

#### 7. 일일 계획 생성 (미리보기)
```http
POST /schedules/smart/cafe/{cafe_id}/daily-plan
Content-Type: application/json

{
  "date": "2025-10-22",
  "post_count": 20
}
```

#### 8. 주간 계획 생성 (미리보기)
```http
POST /schedules/smart/cafe/{cafe_id}/weekly-plan
Content-Type: application/json

{
  "start_date": "2025-10-22",
  "posts_per_day": 20
}
```

#### 9. 자동 스케줄 생성 및 저장
```http
POST /schedules/smart/cafe/{cafe_id}/auto-generate
Content-Type: application/json

{
  "start_date": "2025-10-22",
  "days": 7
}
```

#### 10. 콘텐츠 다양성 분석
```http
GET /schedules/smart/cafe/{cafe_id}/diversity-analysis?days=7
```

### 이미지 생성 관련

#### 11. 이미지 생성
```http
POST /contents/images/generate
Content-Type: application/json

{
  "keyword": "에어컨 설치",
  "content_title": "2024년 에어컨 설치 가이드",
  "template_type": "guide",
  "count": 1
}
```

#### 12. 기존 콘텐츠에 이미지 추가
```http
POST /contents/{content_id}/generate-image?count=1
```

---

## ⚙️ 환경 설정

### .env 파일 업데이트 필요

```env
# OpenAI API (기존)
OPENAI_API_KEY=sk-your-key-here

# Google AI API (새로 추가)
GOOGLE_AI_API_KEY=your-google-ai-key-here
```

### 의존성 설치

```bash
cd backend
pip install -r requirements.txt
```

새로 추가된 패키지:
- `Pillow==10.2.0` - 이미지 처리
- `requests==2.31.0` - HTTP 요청 (이미 있을 수 있음)

---

## 🚀 사용 시나리오

### 시나리오 1: 자동 콘텐츠 생성 (시간 최적화)

```python
# 1. 현재 시간에 최적화된 템플릿으로 콘텐츠 생성
POST /contents/generate
{
  "cafe_id": 1,
  "auto_select_template": true  # 12시면 price_info 자동 선택
}

# 2. 이미지 생성
POST /contents/{content_id}/generate-image?count=1

# 3. 콘텐츠 복사 → 네이버 카페 수동 발행
```

### 시나리오 2: 주간 스케줄 자동 생성

```python
# 1. 주간 스케줄 미리보기
POST /schedules/smart/cafe/1/weekly-plan
{
  "start_date": "2025-10-22",
  "posts_per_day": 20
}

# 2. 스케줄 확정 및 DB 저장
POST /schedules/smart/cafe/1/auto-generate
{
  "start_date": "2025-10-22",
  "days": 7
}

# 3. 매일 해당 시간에 스케줄에 따라 콘텐츠 생성
```

### 시나리오 3: 다양성 분석 및 최적화

```python
# 1. 최근 7일 다양성 분석
GET /schedules/smart/cafe/1/diversity-analysis?days=7

# 결과 예시:
{
  "overall_diversity_score": 75.5,
  "type_diversity_score": 80.0,
  "keyword_diversity_score": 70.0,
  "recommendation": "👍 양호한 다양성입니다. 키워드를 더 추가해보세요."
}

# 2. 부족한 템플릿 타입 확인
# 3. 다음 생성 시 해당 타입 우선 사용
```

---

## 📊 SEO 전략 효과

### 예상 효과
1. **시간대별 최적화** → 트래픽 30-50% 증가
2. **콘텐츠 다양성** → 검색 키워드 커버리지 3배 확대
3. **피크 타임 집중 발행** → 노출 빈도 2배 증가
4. **카페 특화 콘텐츠** → 전문성 강화 → 체류 시간 증가

### 일일 발행 패턴 예시
```
08:00 → troubleshooting (문제 해결)
09:00 → price_info (가격 정보)
10:00 → seasonal (계절 추천)
12:00 → realtime_news (실시간 이슈) ← 피크 타임
14:00 → beginner_faq (초보자 FAQ)
15:00 → case_study (사례 분석)
18:00 → expert_tips (전문가 팁) ← 피크 타임
19:00 → versus (비교 분석) ← 피크 타임
21:00 → detailed_review (상세 리뷰)
23:00 → monthly_report (월간 리포트)
... (총 20개 시간대별 분산 발행)
```

---

## 🔍 테스트 방법

### 1. Backend 서버 재시작

```bash
cd backend
# 가상환경 활성화
source venv/bin/activate  # Mac/Linux
# 또는
venv\Scripts\activate  # Windows

# 서버 실행
python -m app.main
```

### 2. API 문서 확인

브라우저에서 접속:
- **Swagger UI**: http://localhost:8000/docs
- 모든 새로운 엔드포인트 확인 가능

### 3. 테스트 순서

1. 템플릿 목록 조회
   ```
   GET http://localhost:8000/contents/templates/available
   ```

2. 템플릿 추천 확인
   ```
   GET http://localhost:8000/contents/templates/recommend?cafe_category=hvac
   ```

3. 일일 계획 생성
   ```
   POST http://localhost:8000/schedules/smart/cafe/1/daily-plan
   ```

4. 콘텐츠 생성 (자동 템플릿 선택)
   ```
   POST http://localhost:8000/contents/generate
   {
     "cafe_id": 1,
     "auto_select_template": true
   }
   ```

5. 이미지 생성 (Google AI API 키 필요)
   ```
   POST http://localhost:8000/contents/images/generate
   {
     "keyword": "에어컨",
     "content_title": "테스트",
     "template_type": "guide"
   }
   ```

---

## 📝 주의사항

### 1. Google AI API 키 설정
- `.env` 파일에 `GOOGLE_AI_API_KEY` 설정 필수
- Google AI Studio에서 API 키 발급: https://makersuite.google.com/app/apikey
- 키가 없으면 이미지 생성 시 Unsplash 플레이스홀더 사용

### 2. 콘텐츠 다양성 유지
- 매일 다양한 템플릿 사용 권장
- 7일마다 다양성 분석 실행 권장
- 다양성 점수 60점 이상 유지

### 3. 피크 타임 활용
- 12시, 19시는 반드시 발행 권장
- 중요 콘텐츠(가격 정보, 비교)는 피크 타임 우선 배치

---

## 🎯 다음 단계 제안

### 즉시 가능
1. ✅ Backend 서버 재시작
2. ✅ API 테스트 (Swagger UI 사용)
3. ✅ 첫 스케줄 생성 테스트

### Frontend 개발 필요 (선택)
1. 템플릿 선택 UI
2. 스케줄 캘린더 보기
3. 다양성 분석 대시보드
4. 이미지 미리보기 및 다운로드

### 고급 기능 (향후)
1. 자동 발행 (Playwright 사용) - 사용자가 로그인 세션 유지 시
2. 성과 분석 (조회수, 좋아요 추적)
3. A/B 테스트 (템플릿별 성과 비교)

---

## ✅ 완료 체크리스트

- [x] 15가지 템플릿 구현
- [x] 시간대별 스마트 스케줄러
- [x] 카페 카테고리별 최적화
- [x] 키워드 우선순위 자동화 (기존 키워드 매니저 활용)
- [x] 이미지 생성 통합 (Gemini 2.5 Flash)
- [x] API 엔드포인트 12개 추가
- [x] 환경 설정 파일 업데이트
- [x] 의존성 패키지 추가
- [ ] Backend 서버 재시작 및 테스트
- [ ] Frontend 통합 (선택)

---

## 📞 지원

구현 완료된 기능에 대한 질문이나 추가 개발이 필요하면 말씀해주세요!

**주요 파일 위치**:
- 고급 템플릿: `backend/app/services/advanced_template_engine.py`
- 스마트 스케줄러: `backend/app/services/smart_scheduler.py`
- 이미지 생성: `backend/app/services/image_generator.py`
- API 엔드포인트: `backend/app/routers/contents.py`, `backend/app/routers/schedules.py`
