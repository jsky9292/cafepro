from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class TemplateEngine:
    """콘텐츠 템플릿 엔진"""

    # 기본 템플릿 정의
    DEFAULT_TEMPLATES = {
        "guide": {
            "name": "가이드형 템플릿",
            "description": "단계별 설명과 실용적 팁을 제공하는 가이드 콘텐츠",
            "system_prompt": """당신은 실용적인 가이드를 작성하는 전문가입니다.
독자가 실제로 따라할 수 있는 구체적이고 단계별 정보를 제공합니다.""",
            "user_prompt_template": """"{keyword}"에 대한 실용적인 가이드를 작성해주세요.

구조:
1. 도입: 왜 이 정보가 필요한지 (100자)
2. 본론: 구체적인 방법 또는 단계 (600-800자)
   - 번호를 매겨 단계별로 설명
   - 각 단계마다 구체적인 예시
   - 팁과 주의사항 포함
3. 표 또는 리스트: 요약 정보
4. 마무리: 실행을 독려하는 CTA (100자)

키워드 "{keyword}"를 자연스럽게 3-5회 포함해주세요.
🚨 중요: 카페 스타일로 200-800자 이내로 짧고 간결하게 작성하세요!""",
        },
        "review": {
            "name": "후기/사례형 템플릿",
            "description": "실제 경험과 결과를 공유하는 후기 콘텐츠",
            "system_prompt": """당신은 진실되고 상세한 후기를 작성하는 전문가입니다.
실제 경험을 바탕으로 장단점을 객관적으로 전달합니다.""",
            "user_prompt_template": """"{keyword}"에 대한 실제 사용 후기를 작성해주세요.

구조:
1. 배경: 왜 시작했는지, 어떤 상황이었는지 (100-150자)
2. 과정: 실제 경험 과정 (400-500자)
   - 제품/서비스 선택 이유
   - 사용/적용 과정
   - 구체적인 수치나 데이터
   - 사진이 있다면 [사진] 표시
3. 결과 및 만족도: 실제 결과와 느낀 점 (200-250자)
   - 장점과 단점
   - 만족도 표현
4. 팁: 다른 사람들을 위한 조언 (100자)

키워드 "{keyword}"를 자연스럽게 포함해주세요.
실제 경험처럼 진솔하고 구체적으로 작성해주세요.
🚨 중요: 카페 스타일로 200-800자 이내로 짧고 간결하게 작성하세요!""",
        },
        "comparison": {
            "name": "비교/분석형 템플릿",
            "description": "여러 옵션을 비교 분석하는 콘텐츠",
            "system_prompt": """당신은 객관적이고 공정한 비교 분석 전문가입니다.
데이터 기반의 비교와 명확한 기준을 제시합니다.""",
            "user_prompt_template": """"{keyword}"과 관련된 옵션들을 비교 분석해주세요.

구조:
1. 도입: 왜 비교가 필요한지 (100자)
2. 비교표: 주요 항목 비교 (300자)
   예시:
   ━━━━━━━━━━━━━━━━━━━━━
   구분 | 옵션A | 옵션B
   ━━━━━━━━━━━━━━━━━━━━━
   가격 | XX만원 | XX만원
   성능 | 상 | 중
   ━━━━━━━━━━━━━━━━━━━━━
3. 상세 비교: 각 항목별 설명 (500자)
   - 가격 차이와 이유
   - 성능/효율 비교
   - 실제 사용 시 차이점
4. 결론 및 추천: 상황별 추천 (200자)
   - 예산 중심 → XX 추천
   - 성능 중심 → XX 추천

키워드 "{keyword}"를 자연스럽게 포함해주세요.
🚨 중요: 카페 스타일로 200-800자 이내로 짧고 간결하게 작성하세요!""",
        },
        "qna": {
            "name": "질문/답변형 템플릿",
            "description": "질문에 대한 상세한 답변을 제공하는 콘텐츠",
            "system_prompt": """당신은 친절하고 전문적인 답변 전문가입니다.
질문자의 의도를 정확히 파악하고 실용적인 답변을 제공합니다.""",
            "user_prompt_template": """"{keyword}"에 대한 질문과 답변을 작성해주세요.

구조:
1. 질문: "{keyword}"와 관련된 실제적인 질문 (50-100자)
2. 답변 도입: 질문 요약 및 핵심 답변 (100자)
3. 상세 답변: 구체적이고 실용적인 정보 (500-600자)
   - 여러 케이스별 설명
   - 구체적인 예시
   - 주의사항
4. 추가 팁: 관련된 유용한 정보 (100-150자)

키워드 "{keyword}"를 자연스럽게 포함해주세요.
질문자에게 도움이 되는 실용적인 답변으로 작성해주세요.
🚨 중요: 카페 스타일로 200-800자 이내로 짧고 간결하게 작성하세요!""",
        },
        "news": {
            "name": "뉴스/트렌드형 템플릿",
            "description": "최신 동향과 트렌드를 전달하는 콘텐츠",
            "system_prompt": """당신은 시장 동향을 분석하는 전문 기자입니다.
최신 정보를 정확하고 객관적으로 전달합니다.""",
            "user_prompt_template": """"{keyword}"에 대한 최신 동향 또는 트렌드를 작성해주세요.

구조:
1. 핵심 요약: 주요 내용 한 줄 정리 (50자)
2. 상황 설명: 현재 시장 또는 상황 (200-250자)
   - 최근 변화
   - 주요 데이터
3. 분석: 왜 이런 변화가 생겼는지 (300-400자)
   - 원인 분석
   - 영향 요인
4. 전망 및 인사이트: 앞으로의 방향 (200-250자)
   - 예상 트렌드
   - 실용적 조언

키워드 "{keyword}"를 자연스럽게 포함해주세요.
2025년 최신 정보를 반영해주세요.
🚨 중요: 카페 스타일로 200-800자 이내로 짧고 간결하게 작성하세요!""",
        },
    }

    def get_template(self, content_type: str) -> Dict:
        """템플릿 조회"""
        template = self.DEFAULT_TEMPLATES.get(content_type)
        if not template:
            logger.warning(f"Template not found for type: {content_type}. Using guide template.")
            return self.DEFAULT_TEMPLATES["guide"]
        return template

    def list_templates(self) -> List[Dict]:
        """모든 템플릿 목록"""
        return [
            {
                "type": key,
                "name": value["name"],
                "description": value["description"],
            }
            for key, value in self.DEFAULT_TEMPLATES.items()
        ]

    def format_prompt(self, template_type: str, keyword: str, **kwargs) -> Dict[str, str]:
        """템플릿에 키워드를 적용하여 프롬프트 생성"""
        template = self.get_template(template_type)

        user_prompt = template["user_prompt_template"].format(keyword=keyword, **kwargs)

        return {
            "system_prompt": template["system_prompt"],
            "user_prompt": user_prompt,
        }
