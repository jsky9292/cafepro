"""
확장된 템플릿 엔진 - 15가지 다양한 글감 제공
카페별 맞춤 콘텐츠 생성
"""
from typing import Dict, List
import logging
import random
from datetime import datetime

logger = logging.getLogger(__name__)


class AdvancedTemplateEngine:
    """확장된 템플릿 엔진 - 상위노출 최적화"""

    # 15가지 확장 템플릿
    ADVANCED_TEMPLATES = {
        # 1. 가격/시세 정보형
        "price_info": {
            "name": "가격/시세 정보형",
            "category": "정보성",
            "weight": 10,
            "best_time": ["09:00", "12:00", "18:00"],
            "system_prompt": """당신은 시장 가격과 시세 정보를 정확하게 전달하는 전문가입니다.
최신 가격 정보를 표 형태로 정리하여 제공합니다.""",
            "user_prompt_template": """"{keyword}"의 최신 가격/시세 정보를 작성해주세요.

구조:
1. 현재 시세 요약 (100자)
2. 가격표 (표 형태)
   ━━━━━━━━━━━━━━━━━━━━━
   제품/서비스 | 가격 | 비고
   ━━━━━━━━━━━━━━━━━━━━━
   옵션A | XX만원 | 설명
   옵션B | XX만원 | 설명
   ━━━━━━━━━━━━━━━━━━━━━
3. 가격 변동 추이 (200자)
4. 가격 영향 요인 (200자)
5. 구매 시기 추천 (100자)

키워드 "{keyword}"를 자연스럽게 포함하세요.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 2. 문제해결/트러블슈팅
        "troubleshooting": {
            "name": "문제해결/트러블슈팅",
            "category": "실용성",
            "weight": 9,
            "best_time": ["10:00", "15:00", "20:00"],
            "system_prompt": """당신은 실제 문제를 해결해주는 전문 기술자입니다.
구체적인 해결 방법을 단계별로 제시합니다.""",
            "user_prompt_template": """"{keyword}" 관련 흔한 문제와 해결 방법을 작성해주세요.

구조:
1. 문제 증상 설명 (100자)
2. 원인 분석 (150자)
   - 주요 원인 3가지
3. 해결 방법 (500자)
   [방법 1] 즉시 해결
   - 1단계: XXX
   - 2단계: XXX

   [방법 2] 근본 해결
   - 절차 설명

4. 예방법 (100자)
5. 전문가 도움이 필요한 경우 (50자)

실제 경험을 바탕으로 작성한 것처럼 구체적으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 3. 계절별 추천
        "seasonal": {
            "name": "계절별 추천",
            "category": "시즌성",
            "weight": 8,
            "best_time": ["11:00", "19:00"],
            "system_prompt": """당신은 계절에 맞는 최적의 추천을 제공하는 전문가입니다.
현재 계절과 날씨를 고려한 실용적 조언을 제공합니다.""",
            "user_prompt_template": """"{keyword}"의 계절별 추천 정보를 작성해주세요.

현재 계절을 고려하여 작성:
1. 이번 시즌 추천 이유 (150자)
2. 시즌별 비교 (300자)
   🌸 봄: XXX
   ☀️ 여름: XXX
   🍂 가을: XXX
   ❄️ 겨울: XXX

3. 현재 시즌 베스트 선택 (300자)
   - 추천 제품/서비스
   - 선택 이유

4. 시즌 한정 혜택/팁 (150자)
5. 다음 시즌 준비 (100자)

계절감 있게 작성하세요.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 4. 실시간 이슈/뉴스
        "realtime_news": {
            "name": "실시간 이슈/뉴스",
            "category": "시의성",
            "weight": 10,
            "best_time": ["08:00", "12:00", "17:00"],
            "system_prompt": """당신은 최신 동향과 이슈를 빠르게 전달하는 뉴스 전문가입니다.
시의성 있는 정보를 간결하고 정확하게 전달합니다.""",
            "user_prompt_template": """"{keyword}" 관련 최신 동향/이슈를 작성해주세요.

구조:
1. 속보 요약 (50자)
   "🔥 긴급! XXX"

2. 주요 내용 (300자)
   - 무슨 일이?
   - 언제부터?
   - 영향 범위?

3. 전문가 분석 (300자)
   - 원인
   - 예상 영향

4. 소비자 대응 방법 (200자)
5. 향후 전망 (100자)

시의성 있고 긴박감 있게 작성.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 5. 초보자 FAQ
        "beginner_faq": {
            "name": "초보자 FAQ",
            "category": "교육성",
            "weight": 7,
            "best_time": ["10:00", "14:00", "21:00"],
            "system_prompt": """당신은 초보자도 쉽게 이해할 수 있도록 설명하는 교육 전문가입니다.
어려운 용어는 쉽게 풀어서 설명합니다.""",
            "user_prompt_template": """"{keyword}" 초보자가 자주 묻는 질문 5가지를 작성해주세요.

구조:
Q1. [가장 많이 묻는 질문]
A: 쉽게 설명 (150자)
   💡 핵심 팁

Q2. [두 번째 많은 질문]
A: 답변 (150자)
   ⚠️ 주의사항

Q3. [세 번째 질문]
A: 답변 (150자)

Q4. [네 번째 질문]
A: 답변 (150자)

Q5. [다섯 번째 질문]
A: 답변 (150자)

초보자 눈높이에 맞춰 친절하게.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 6. 전문가 팁
        "expert_tips": {
            "name": "전문가 팁",
            "category": "전문성",
            "weight": 8,
            "best_time": ["09:00", "13:00", "19:00"],
            "system_prompt": """당신은 업계 10년차 이상의 베테랑 전문가입니다.
일반인은 모르는 프로의 노하우를 공유합니다.""",
            "user_prompt_template": """"{keyword}"에 대한 전문가만 아는 팁 5가지를 작성해주세요.

구조:
🎯 전문가 팁 5선

[TIP 1] 제목
- 왜 중요한가: (100자)
- 실천 방법: (100자)
- 실제 효과: (50자)

[TIP 2] 제목
- 설명 (250자)

[TIP 3] 제목
- 설명 (250자)

[TIP 4] 제목
- 설명 (250자)

[TIP 5] 제목
- 설명 (250자)

전문가의 어투로, 구체적인 수치와 경험 포함.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 7. 체크리스트
        "checklist": {
            "name": "체크리스트",
            "category": "실용성",
            "weight": 9,
            "best_time": ["11:00", "16:00", "20:00"],
            "system_prompt": """당신은 빠뜨리지 말아야 할 항목들을 체계적으로 정리하는 전문가입니다.
실천 가능한 체크리스트를 제공합니다.""",
            "user_prompt_template": """"{keyword}" 관련 체크리스트를 작성해주세요.

구조:
📋 {keyword} 완벽 체크리스트

【구매 전 체크】
□ 항목 1: 설명 (80자)
□ 항목 2: 설명 (80자)
□ 항목 3: 설명 (80자)

【구매 시 체크】
□ 항목 1: 설명 (80자)
□ 항목 2: 설명 (80자)
□ 항목 3: 설명 (80자)

【구매 후 체크】
□ 항목 1: 설명 (80자)
□ 항목 2: 설명 (80자)
□ 항목 3: 설명 (80자)

⚡ 꼭 확인해야 할 필수 항목 3가지
1. XXX (50자)
2. XXX (50자)
3. XXX (50자)

실용적이고 구체적으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 8. 용어 설명
        "terminology": {
            "name": "용어 설명",
            "category": "교육성",
            "weight": 6,
            "best_time": ["10:00", "15:00"],
            "system_prompt": """당신은 전문 용어를 쉽게 풀어 설명하는 교육자입니다.
어려운 개념을 일상 언어로 설명합니다.""",
            "user_prompt_template": """"{keyword}" 관련 핵심 용어 5가지를 설명해주세요.

구조:
📚 알아두면 좋은 용어 사전

1️⃣ 용어명
뜻: 간단 설명 (100자)
예시: 실생활 예시 (100자)
💡 알면 좋은 팁: (50자)

2️⃣ 용어명
설명 + 예시 (250자)

3️⃣ 용어명
설명 + 예시 (250자)

4️⃣ 용어명
설명 + 예시 (250자)

5️⃣ 용어명
설명 + 예시 (250자)

쉽고 재미있게 설명.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 9. 사례 연구
        "case_study": {
            "name": "사례 연구",
            "category": "경험담",
            "weight": 8,
            "best_time": ["12:00", "19:00", "22:00"],
            "system_prompt": """당신은 실제 사례를 분석하고 교훈을 도출하는 분석가입니다.
구체적인 숫자와 결과를 포함합니다.""",
            "user_prompt_template": """"{keyword}"의 성공/실패 사례를 작성해주세요.

구조:
📊 실제 사례 분석

[배경]
- 상황: (150자)
- 목표: (50자)

[과정]
1단계: XXX (100자)
2단계: XXX (100자)
3단계: XXX (100자)

[결과]
✅ 성공 요인
- 요인 1: (80자)
- 요인 2: (80자)

⚠️ 실패 요인 (해당시)
- 요인 1: (80자)

📈 수치로 보는 결과
- 변화 1: XX% 개선
- 변화 2: XX만원 절감

💡 이 사례에서 배울 점
- 교훈 (150자)

구체적인 숫자와 기간 포함.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 10. 제품 리뷰 (심화)
        "detailed_review": {
            "name": "상세 제품 리뷰",
            "category": "리뷰",
            "weight": 9,
            "best_time": ["14:00", "20:00"],
            "system_prompt": """당신은 공정하고 상세한 제품 리뷰를 작성하는 전문 리뷰어입니다.
장단점을 객관적으로 평가합니다.""",
            "user_prompt_template": """"{keyword}" 제품을 상세 리뷰해주세요.

구조:
⭐ 종합 평점: X.X/5.0

【기본 정보】
- 제품명:
- 가격대:
- 제조사:

【상세 평가】
성능: ★★★★☆ 4.0
- 평가 내용 (150자)

디자인: ★★★★★ 5.0
- 평가 내용 (150자)

가성비: ★★★☆☆ 3.0
- 평가 내용 (150자)

【장점】
✅ 장점 1 (100자)
✅ 장점 2 (100자)
✅ 장점 3 (100자)

【단점】
❌ 단점 1 (100자)
❌ 단점 2 (100자)

【총평 및 추천】
- 추천 대상: (100자)
- 비추천 대상: (100자)
- 최종 의견: (100자)

솔직하고 구체적으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 11. 업체 소개/추천
        "vendor_intro": {
            "name": "업체 소개/추천",
            "category": "정보성",
            "weight": 7,
            "best_time": ["11:00", "17:00"],
            "system_prompt": """당신은 검증된 업체 정보를 제공하는 추천 전문가입니다.
객관적 기준으로 업체를 평가합니다.""",
            "user_prompt_template": """"{keyword}" 관련 업체 선정 가이드를 작성해주세요.

구조:
🏢 좋은 업체 선정 방법

【선정 기준】
1. 필수 확인 사항 (200자)
   ✓ 사업자 등록
   ✓ 자격증/면허
   ✓ 보험 가입

2. 평가 항목 (400자)
   - 경력: 체크 방법
   - 가격: 적정선
   - 후기: 확인 방법
   - A/S: 보증 기간

【주의사항】
🚫 피해야 할 업체 특징
- 특징 1 (100자)
- 특징 2 (100자)

【비교 방법】
- 견적 비교 팁 (150자)
- 계약 시 체크 (150자)

💡 현명한 선택 팁 (100자)

객관적이고 실용적으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 12. 월간 동향 리포트
        "monthly_report": {
            "name": "월간 동향 리포트",
            "category": "분석",
            "weight": 7,
            "best_time": ["09:00", "18:00"],
            "system_prompt": """당신은 시장 동향을 분석하는 애널리스트입니다.
데이터 기반의 인사이트를 제공합니다.""",
            "user_prompt_template": """"{keyword}" 이번 달 동향을 분석해주세요.

구조:
📊 XXXX년 XX월 {keyword} 동향 분석

【이달의 핵심】
- 요약 (100자)

【주요 이슈 TOP 3】
1위: 이슈명
- 내용 (150자)
- 영향 (100자)

2위: 이슈명
- 내용 (150자)

3위: 이슈명
- 내용 (150자)

【가격 동향】
- 변동 추이 (150자)
- 원인 분석 (100자)

【소비자 관심사】
- 검색 키워드 분석 (150자)

【다음 달 전망】
- 예측 (150자)
- 대응 방법 (100자)

전문적이고 데이터 기반으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 13. 비용 절감 가이드
        "cost_saving": {
            "name": "비용 절감 가이드",
            "category": "실용성",
            "weight": 10,
            "best_time": ["10:00", "14:00", "19:00"],
            "system_prompt": """당신은 합리적 소비를 돕는 재테크 전문가입니다.
구체적인 절감 방법과 금액을 제시합니다.""",
            "user_prompt_template": """"{keyword}" 비용을 절감하는 방법을 작성해주세요.

구조:
💰 {keyword} 비용 30% 줄이는 법

【현실 체크】
- 일반적 비용: XX만원
- 절감 후 비용: XX만원
- 절감액: XX만원 💵

【절감 방법 5가지】

1️⃣ 방법명
💰 절감액: XX만원
📝 실행 방법: (150자)
⏰ 적용 시기:

2️⃣ 방법명
절감액 + 방법 (200자)

3️⃣ 방법명
절감액 + 방법 (200자)

4️⃣ 방법명
절감액 + 방법 (200자)

5️⃣ 방법명
절감액 + 방법 (200자)

【주의사항】
⚠️ 절약하다 오히려 손해보는 경우
- 주의점 (100자)

구체적인 금액 포함.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 14. 비교 대결
        "versus": {
            "name": "비교 대결 (VS)",
            "category": "비교",
            "weight": 9,
            "best_time": ["12:00", "18:00", "21:00"],
            "system_prompt": """당신은 두 옵션을 공정하게 비교하는 전문 분석가입니다.
데이터 기반의 객관적 비교를 제공합니다.""",
            "user_prompt_template": """"{keyword}"의 두 가지 옵션을 비교해주세요.

구조:
⚡ A vs B 완벽 비교

【라운드 1: 가격】
A: XX만원
B: XX만원
승자: X (이유 100자)

【라운드 2: 성능】
A: 평가 (100자)
B: 평가 (100자)
승자: X (이유 80자)

【라운드 3: 유지비】
A: 평가 (100자)
B: 평가 (100자)
승자: X (이유 80자)

【라운드 4: 편의성】
A: 평가 (100자)
B: 평가 (100자)
승자: X (이유 80자)

【종합 비교표】
━━━━━━━━━━━━━━━━━━━━━
항목 | A | B | 승자
━━━━━━━━━━━━━━━━━━━━━
가격 | ○ | X | A
성능 | X | ○ | B
━━━━━━━━━━━━━━━━━━━━━

【최종 판정】
✅ A 추천: (상황 설명 100자)
✅ B 추천: (상황 설명 100자)

재미있고 명확하게.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },

        # 15. 환율/시황 정보 (무역 카페용)
        "market_rate": {
            "name": "환율/시황 정보",
            "category": "시황",
            "weight": 10,
            "best_time": ["08:00", "09:00", "17:00"],
            "system_prompt": """당신은 실시간 환율과 시장 상황을 분석하는 전문가입니다.
무역 실무자에게 필요한 정보를 제공합니다.""",
            "user_prompt_template": """"{keyword}" 관련 오늘의 환율/시황을 작성해주세요.

구조:
📈 오늘의 환율 & 시황 (XX월 XX일)

【주요 환율】
🇺🇸 USD: 1,XXX원 (전일대비 +X원)
🇨🇳 CNY: XXX원 (전일대비 -X원)
🇯🇵 JPY: X.XX원 (전일대비 +X원)

【변동 분석】
- 상승/하락 원인 (200자)
- 주요 영향 요인 (150자)

【실무 영향】
📦 수입업자: (150자)
📤 수출업자: (150자)

【이번 주 전망】
- 예상 흐름 (150자)
- 대응 전략 (150자)

💡 환율 활용 팁
- 실용 팁 (100자)

시의성 있고 실무적으로.
🚨 중요: 총 200-800자로 짧고 간결하게 작성하세요! (카페 스타일)""",
        },
    }

    def get_templates_by_category(self, category: str = None) -> List[Dict]:
        """카테고리별 템플릿 조회"""
        if not category:
            return list(self.ADVANCED_TEMPLATES.values())

        return [
            template for template in self.ADVANCED_TEMPLATES.values()
            if template.get("category") == category
        ]

    def get_template_by_weight(self, min_weight: int = 7) -> Dict:
        """가중치 기반 랜덤 선택"""
        eligible = [
            (name, template) for name, template in self.ADVANCED_TEMPLATES.items()
            if template["weight"] >= min_weight
        ]

        if not eligible:
            eligible = list(self.ADVANCED_TEMPLATES.items())

        # 가중치 기반 확률적 선택
        weights = [t[1]["weight"] for t in eligible]
        selected = random.choices(eligible, weights=weights, k=1)[0]

        return {"type": selected[0], **selected[1]}

    def get_template_by_time(self, current_hour: int = None) -> Dict:
        """현재 시간에 최적화된 템플릿 선택"""
        if current_hour is None:
            current_hour = datetime.now().hour

        current_time = f"{current_hour:02d}:00"

        # 현재 시간에 맞는 템플릿 찾기
        matching = []
        for name, template in self.ADVANCED_TEMPLATES.items():
            best_times = template.get("best_time", [])
            for best_time in best_times:
                best_hour = int(best_time.split(":")[0])
                if abs(best_hour - current_hour) <= 1:  # 1시간 오차 허용
                    matching.append((name, template))
                    break

        if matching:
            selected = random.choice(matching)
            return {"type": selected[0], **selected[1]}

        # 없으면 가중치 기반 선택
        return self.get_template_by_weight()

    def get_diverse_templates(self, count: int = 5) -> List[Dict]:
        """다양한 템플릿 세트 선택 (중복 없이)"""
        templates = list(self.ADVANCED_TEMPLATES.items())
        selected = random.sample(templates, min(count, len(templates)))

        return [{"type": name, **template} for name, template in selected]

    def get_cafe_optimized_templates(self, cafe_category: str) -> List[str]:
        """카페 카테고리별 최적화된 템플릿 추천"""

        # 냉난방 카페 최적 템플릿
        hvac_templates = [
            "price_info",  # 시세 정보
            "troubleshooting",  # 문제 해결
            "seasonal",  # 계절별 추천
            "beginner_faq",  # 초보자 FAQ
            "cost_saving",  # 비용 절감
            "versus",  # 제품 비교
            "checklist",  # 구매 체크리스트
            "detailed_review",  # 제품 리뷰
        ]

        # 무역 카페 최적 템플릿
        trade_templates = [
            "market_rate",  # 환율 정보
            "realtime_news",  # 실시간 이슈
            "expert_tips",  # 전문가 팁
            "case_study",  # 사례 연구
            "vendor_intro",  # 업체 소개
            "monthly_report",  # 월간 동향
            "terminology",  # 용어 설명
        ]

        if cafe_category == "hvac":
            return hvac_templates
        elif cafe_category == "trade":
            return trade_templates
        else:
            # 기타는 모든 템플릿 사용
            return list(self.ADVANCED_TEMPLATES.keys())

    def format_prompt(self, template_type: str, keyword: str, **kwargs) -> Dict[str, str]:
        """템플릿에 키워드를 적용하여 프롬프트 생성"""
        template = self.ADVANCED_TEMPLATES.get(template_type)

        if not template:
            logger.warning(f"Template not found for type: {template_type}. Using price_info template.")
            template = self.ADVANCED_TEMPLATES["price_info"]

        user_prompt = template["user_prompt_template"].format(keyword=keyword, **kwargs)

        return {
            "system_prompt": template["system_prompt"],
            "user_prompt": user_prompt,
        }

    def create_content_plan(
        self,
        cafe_category: str,
        daily_count: int = 20
    ) -> List[Dict]:
        """하루 콘텐츠 계획 생성"""

        optimized_templates = self.get_cafe_optimized_templates(cafe_category)
        plan = []

        # 시간대별 분배
        time_slots = [
            "08:00", "09:00", "10:00", "11:00",
            "12:00", "13:00", "14:00", "15:00",
            "16:00", "17:00", "18:00", "19:00",
            "20:00", "21:00", "22:00"
        ]

        for i in range(daily_count):
            # 시간대 선택 (순환)
            time_slot = time_slots[i % len(time_slots)]

            # 해당 시간에 맞는 템플릿 선택
            hour = int(time_slot.split(":")[0])
            template = self.get_template_by_time(hour)

            # 최적화된 템플릿 중에서만 선택
            if template["type"] not in optimized_templates:
                template_type = random.choice(optimized_templates)
                template = {"type": template_type, **self.ADVANCED_TEMPLATES[template_type]}

            plan.append({
                "time": time_slot,
                "template_type": template["type"],
                "template_name": template["name"],
                "category": template["category"],
                "weight": template["weight"],
            })

        return plan
