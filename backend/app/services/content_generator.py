import google.generativeai as genai
from app.config import settings
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ContentGenerator:
    """Gemini 기반 콘텐츠 생성 엔진"""

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)

    def _extract_response_text(self, response) -> str:
        """Gemini 응답에서 안전하게 텍스트 추출"""
        try:
            return response.text.strip()
        except Exception as e:
            # multi-part 응답인 경우 (ValueError, AttributeError 등)
            logger.warning(f"Direct text access failed: {str(e)}")

            if hasattr(response, 'candidates') and response.candidates:
                logger.info(f"Number of candidates: {len(response.candidates)}")

                if len(response.candidates) > 0:
                    candidate = response.candidates[0]
                    logger.info(f"Candidate finish_reason: {candidate.finish_reason if hasattr(candidate, 'finish_reason') else 'N/A'}")

                    if hasattr(candidate, 'content') and candidate.content:
                        parts = candidate.content.parts if hasattr(candidate.content, 'parts') else []
                        logger.info(f"Number of parts: {len(parts)}")

                        if parts and len(parts) > 0:
                            text = parts[0].text.strip() if hasattr(parts[0], 'text') else ""
                            if text:
                                return text

                        # 안전 필터가 작동했는지 확인
                        if hasattr(candidate, 'safety_ratings'):
                            logger.warning(f"Safety ratings: {candidate.safety_ratings}")

                        # finish_reason 자세히 확인
                        if hasattr(candidate, 'finish_reason'):
                            logger.error(f"Finish reason value: {candidate.finish_reason}")
                            # 1=STOP, 2=MAX_TOKENS, 3=SAFETY, 4=RECITATION, 5=OTHER

            # prompt 내용 로깅
            logger.error(f"Prompt that caused the issue (first 500 chars): {str(response.prompt_feedback)[:500] if hasattr(response, 'prompt_feedback') else 'N/A'}")
            logger.error(f"Response candidates: {response.candidates if hasattr(response, 'candidates') else 'N/A'}")
            raise ValueError("No text content in response")

    async def generate_content(
        self,
        keyword: str,
        content_type: str,
        template_prompt: Optional[str] = None,
        additional_instructions: Optional[str] = None,
        min_length: int = 200,
        max_length: int = 800,
        naver_analysis: Optional[Dict[str, Any]] = None,
        cafe_role: str = "member",
    ) -> Dict[str, Any]:
        """
        네이버 카페 콘텐츠 생성

        Args:
            keyword: 타겟 키워드
            content_type: 콘텐츠 타입 (guide, review, comparison, qna, news)
            template_prompt: 템플릿 프롬프트 (선택)
            additional_instructions: 추가 지시사항
            min_length: 최소 글자수 (기본 200자 - 카페 특성)
            max_length: 최대 글자수 (기본 800자 - 카페 특성)
            naver_analysis: 네이버 검색 분석 결과 (선택)
            cafe_role: 카페 역할 (admin, staff, member)

        Returns:
            생성된 콘텐츠 (title, content)
        """
        try:
            system_prompt = self._build_system_prompt(content_type)
            user_prompt = self._build_user_prompt(
                keyword=keyword,
                content_type=content_type,
                template_prompt=template_prompt,
                additional_instructions=additional_instructions,
                min_length=min_length,
                max_length=max_length,
                naver_analysis=naver_analysis,
                cafe_role=cafe_role,
            )

            logger.info(f"Generating content for keyword: {keyword}, type: {content_type}")

            # Gemini API 호출
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            response = self.model.generate_content(
                full_prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 500,  # 800자 제한 (한글 800자 = 약 400-500 토큰)
                }
            )

            generated_text = self._extract_response_text(response)

            # 제목과 본문 분리
            title, content = self._extract_title_and_content(generated_text)

            # 글자수 제한 강제 적용
            total_length = len(title) + len(content)
            if total_length > max_length:
                logger.warning(f"Content exceeds max_length ({total_length} > {max_length}). Truncating...")
                # 제목은 유지하고 본문만 자르기
                allowed_content_length = max_length - len(title) - 10  # 여유분 10자
                if allowed_content_length > 0:
                    content = content[:allowed_content_length] + "..."
                else:
                    # 제목이 너무 긴 경우
                    title = title[:50]
                    content = content[:max_length - len(title) - 10] + "..."

                total_length = len(title) + len(content)
                logger.info(f"Truncated to {total_length} chars")

            logger.info(f"Content generated successfully. Length: {len(content)} chars (total: {total_length})")

            return {
                "title": title,
                "content": content,
                "raw_output": generated_text,
            }

        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            raise

    def _build_system_prompt(self, content_type: str) -> str:
        """시스템 프롬프트 생성 - 네이버 카페 전용"""
        base_prompt = """당신은 네이버 카페 글쓰기 전문가입니다.
카페 회원들과 소통하는 친근하고 공감 가는 글을 작성하며, 다음 원칙을 따릅니다:

**카페 글쓰기 핵심 원칙:**
1. 짧고 간결: 200-800자 내외로 핵심만 전달
2. 대화체 톤: 친근하고 편안한 말투 ("~해요", "~이에요", "~네요")
3. 커뮤니티 참여: 댓글/공감 유도, 질문 던지기
4. 실제 경험: 구체적이고 현실적인 내용
5. 적절한 이모티콘: 친근함을 위해 2-5개 정도 자연스럽게 사용
6. 자연스러운 키워드: SEO가 아닌 자연스러운 대화 속 키워드 사용
7. 진정성: 광고 느낌 X, 진솔한 공유/질문

**피해야 할 것:**
- 블로그 같은 긴 글
- 딱딱한 전문 용어
- 광고/홍보 느낌
- 과도한 키워드 반복
"""

        type_specific = {
            "guide": """
**정보공유형 글쓰기 (카페 초기 활성화용):**
- 실제 경험 기반의 유용한 정보 공유
- "제가 직접 해봤는데요~", "이렇게 하니까 좋더라구요" 식 시작
- 3-5개 핵심 팁만 간단히
- 마무리에 "도움 되셨나요?", "다른 분들은 어떻게 하시나요?" 등 질문 유도
""",
            "review": """
**후기형 글쓰기:**
- 실제 사용 후기, 경험담 중심
- 솔직한 장단점 공유
- "저만 이런가요?", "여러분도 그러신가요?" 공감 유도
- 구체적인 사용 기간, 상황 언급
- 다른 회원들의 경험도 궁금하다는 뉘앙스
""",
            "comparison": """
**비교/정보공유형 글쓰기:**
- 2-3가지만 간단히 비교
- "저는 이렇게 써봤는데 어떠신가요?" 톤
- 표나 구조보다는 자연스러운 문장으로
- 개인 의견임을 명확히
""",
            "qna": """
**질문형 글쓰기 (게시판별 활용):**
- 구체적이고 진솔한 질문
- 상황 설명은 짧게, 질문은 명확히
- "혹시 아시는 분 계신가요?", "경험 있으신 분 조언 부탁드려요" 등
- 다른 회원들의 답변을 기다리는 느낌
""",
            "news": """
**트렌드/정보공유형 글쓰기:**
- 최신 트렌드를 발견한 느낌으로
- "요즘 이런 거 알고 계셨나요?" 톤
- 짧게 핵심만 전달
- "저도 최근에 알았는데~" 친근한 시작
""",
        }

        return base_prompt + type_specific.get(content_type, type_specific["guide"])

    def _build_user_prompt(
        self,
        keyword: str,
        content_type: str,
        template_prompt: Optional[str],
        additional_instructions: Optional[str],
        min_length: int,
        max_length: int,
        naver_analysis: Optional[Dict[str, Any]] = None,
        cafe_role: str = "member",  # admin, staff, member
    ) -> str:
        """유저 프롬프트 생성 - 카페 역할별"""

        # 역할별 톤 설정
        role_instructions = {
            "admin": """
**카페 관리자 톤:**
- 공식적이고 신뢰감 있는 말투
- "안녕하세요 회원 여러분", "카페 운영진입니다" 등
- 정보 전달 위주, 명확하고 체계적
- 이모티콘 최소한 사용 (1-2개)
- 공지/안내/규칙 느낌
""",
            "staff": """
**카페 스텝 톤:**
- 친근하면서도 신뢰감 있는 말투
- "안녕하세요~", "카페 스텝 OOO입니다"
- 정보 공유와 가이드 제공
- 이모티콘 적당히 사용 (2-3개)
- 도움을 주는 선배 회원 느낌
""",
            "member": """
**일반 회원 톤:**
- 편안하고 대화적인 말투
- "혹시~", "저만 그런가요?", "궁금해서요"
- 질문/후기/경험 공유 중심
- 이모티콘 자연스럽게 사용 (3-5개)
- 같은 회원끼리 소통하는 느낌
- 댓글/공감 유도 적극적
"""
        }

        if template_prompt:
            # 템플릿이 있으면 템플릿 사용
            prompt = template_prompt.format(keyword=keyword)
        else:
            # 기본 프롬프트
            prompt = f"""🚨🚨🚨 중요: 반드시 {min_length}-{max_length}자 이내로 작성! 🚨🚨🚨

당신은 네이버 카페 글을 작성합니다. 블로그가 아닙니다!

━━━━━━━━━━━━━━━━━━━━━━
⚠️ 절대 규칙 (위반 시 실패):
━━━━━━━━━━━━━━━━━━━━━━
1. 총 글자수: {min_length}-{max_length}자 (제목 포함)
2. 블로그 형식 ❌ 금지!
3. 긴 설명 ❌ 금지!
4. {max_length}자 초과 ❌ 절대 금지!

━━━━━━━━━━━━━━━━━━━━━━
✅ 카페 글 작성 방법:
━━━━━━━━━━━━━━━━━━━━━━
- 제목: 20-30자 (핵심 키워드 포함)
- 본문: {min_length - 30}-{max_length - 30}자
- 구조: 도입 1-2줄 + 본론 2-3문장 + 마무리 1줄
- 톤: 친근한 대화체
- 이모티콘: 2-3개 정도만

━━━━━━━━━━━━━━━━━━━━━━
📝 작성 정보:
━━━━━━━━━━━━━━━━━━━━━━
키워드: {keyword}
타입: {content_type}
역할: {cafe_role}

{role_instructions.get(cafe_role, role_instructions["member"])}

━━━━━━━━━━━━━━━━━━━━━━
🚨 다시 한번 강조:
━━━━━━━━━━━━━━━━━━━━━━
전체 글자수(제목+본문): {min_length}-{max_length}자
이것만 지키세요!
"""

        # 네이버 카페 상위노출 전략
        prompt += """

**🎯 네이버 카페 상위노출 전략:**

**카페 초기 단계 전략 (정보공유형 70% 권장):**
- 검색 유입이 가능한 정보성 콘텐츠 작성
- 제목에 검색 키워드 자연스럽게 포함
- 관리자/스텝 역할로 신뢰도 확보
- 카페 대표 콘텐츠로 만들 수 있는 완성도

**카페 성장 단계 전략 (참여 유도):**
- 질문형 글로 댓글 유도 (30-40%)
- 후기형 글로 공감대 형성 (20-30%)
- 회원들의 경험 공유 유도

**상위노출 핵심 요소:**
1. 제목: 검색어 + 클릭 유도 (20-30자)
2. 본문: 실제 검색 의도에 맞는 답변
3. 참여: 댓글/공감을 유도하는 질문으로 마무리
4. 키워드: 자연스럽게 2-3회 언급 (억지 X)
5. 시의성: "2025년", "요즘", "최근" 등 시간 정보

"""

        # 네이버 분석 결과 추가
        if naver_analysis:
            prompt += "\n## 📊 네이버 검색 트렌드 분석 결과\n"
            prompt += f"인기도 점수: {naver_analysis.get('popularity_score', 0)}점\n\n"

            # 검색 상위 카페 주제 (카페는 카페 참고!)
            if naver_analysis.get('top_cafe_posts'):
                prompt += "### 💬 현재 검색 상위 카페 글 주제 (벤치마킹!):\n"
                for i, post in enumerate(naver_analysis['top_cafe_posts'][:5], 1):
                    prompt += f"{i}. {post.get('title', '')}\n"
                prompt += "\n**→ 위 카페 글들의 제목 패턴을 참고하되, 더 클릭하고 싶게 만드세요!**\n\n"

            # 검색 상위 블로그 주제
            if naver_analysis.get('top_blog_posts'):
                prompt += "### 🔥 현재 검색 상위 블로그 주제 (정보 참고용):\n"
                for i, post in enumerate(naver_analysis['top_blog_posts'][:3], 1):
                    prompt += f"{i}. {post.get('title', '')}\n"
                prompt += "\n**→ 블로그 정보를 카페 스타일로 재해석하세요!**\n\n"

            # AI 추천
            if naver_analysis.get('content_suggestions'):
                prompt += "### 💡 콘텐츠 제안:\n"
                for suggestion in naver_analysis['content_suggestions']:
                    prompt += f"- {suggestion}\n"
                prompt += "\n"

            prompt += """**트렌드 반영 전략:**
- 검색 상위 카페 글의 톤과 형식을 벤치마킹
- 사람들이 실제로 궁금해하는 내용 중심
- 블로그보다 더 친근하고 쉽게 작성
- 카페 커뮤니티 특성에 맞게 댓글 유도

"""

        if additional_instructions:
            prompt += f"\n추가 지시사항:\n{additional_instructions}\n"

        prompt += """

출력 형식:
[제목] 여기에 제목 작성

여기부터 본문 작성...

"""

        # 최종 경고: 글자수 제한을 가장 마지막에 강조
        prompt += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨🚨🚨 최종 확인 - 절대 준수 사항 🚨🚨🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ 총 글자수 (제목 + 본문): {min_length}-{max_length}자
⚠️ {max_length}자를 1자라도 초과하면 안 됩니다!
⚠️ 블로그 스타일로 쓰지 마세요! 카페 스타일로!
⚠️ 짧고 간결하게! 핵심만!

지금 바로 {min_length}-{max_length}자 이내로 작성하세요!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

        return prompt

    async def generate_titles(
        self,
        keyword: str,
        count: int = 10,
        naver_analysis: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """
        키워드 기반 제목 생성

        Args:
            keyword: 타겟 키워드
            count: 생성할 제목 개수 (기본 10개)
            naver_analysis: 네이버 검색 분석 결과 (선택)

        Returns:
            생성된 제목 리스트
        """
        try:
            # 현재 계절 정보
            from datetime import datetime
            current_month = datetime.now().month
            season = self._get_current_season(current_month)

            prompt = f"""다음 키워드에 대해 네이버 카페에 적합한 글 제목을 {count}개 생성해주세요.

키워드: {keyword}
현재 계절: {season}
현재 시점: {datetime.now().year}년 {current_month}월

"""

            # 네이버 분석 결과 추가
            if naver_analysis:
                prompt += f"""
📊 네이버 검색 트렌드 분석:
- 블로그 검색 결과: {naver_analysis.get('blog_count', 0):,}개
- 카페 검색 결과: {naver_analysis.get('cafe_count', 0):,}개
- 뉴스 검색 결과: {naver_analysis.get('news_count', 0):,}개
- 인기도 점수: {naver_analysis.get('popularity_score', 0)}점

🔥 현재 검색 상위 블로그 주제:
"""
                for i, post in enumerate(naver_analysis.get('top_blog_posts', [])[:5], 1):
                    prompt += f"{i}. {post.get('title', '')}\n"

                if naver_analysis.get('top_cafe_posts'):
                    prompt += "\n💬 현재 검색 상위 카페 주제:\n"
                    for i, post in enumerate(naver_analysis.get('top_cafe_posts', [])[:5], 1):
                        prompt += f"{i}. {post.get('title', '')}\n"

            prompt += f"""
**제목 작성 가이드라인:**
1. 네이버 카페 글 형식으로 작성 (블로그 X)
2. 현재 계절({season})과 시점(2025년)을 반영
3. 검색 상위 주제들의 패턴을 참고하되 독창적으로
4. 키워드 "{keyword}"를 자연스럽게 포함
5. 클릭하고 싶게 만드는 제목
6. 각 제목은 20-30자 내외

**출력 형식:**
1. 제목1
2. 제목2
...
{count}. 제목{count}

위 형식으로 정확히 {count}개의 제목만 출력하세요.
"""

            logger.info(f"Generating {count} titles for keyword: {keyword}")

            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.9,  # 창의성을 위해 높임
                    "max_output_tokens": 1000,
                }
            )

            generated_text = self._extract_response_text(response)

            # 제목 추출
            titles = []
            for line in generated_text.split("\n"):
                line = line.strip()
                # "1. ", "2. " 등의 패턴 제거
                if line and any(line.startswith(f"{i}. ") for i in range(1, count + 1)):
                    title = line.split(". ", 1)[1] if ". " in line else line
                    titles.append(title.strip())

            # 정확히 count개 반환
            if len(titles) < count:
                logger.warning(f"Generated only {len(titles)} titles, expected {count}")

            return titles[:count]

        except Exception as e:
            logger.error(f"Error generating titles: {str(e)}")
            raise

    async def extract_related_keywords(
        self,
        keyword: str,
        count: int = 10,
        naver_analysis: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """
        메인 키워드에서 연관 키워드 추출

        Args:
            keyword: 메인 키워드
            count: 추출할 연관 키워드 개수 (기본 10개)
            naver_analysis: 네이버 검색 분석 결과 (선택)

        Returns:
            연관 키워드 리스트
        """
        try:
            prompt = f""""{keyword}"와 관련된 키워드 {count}개를 생성하세요.

조건:
- 검색할 만한 형태
- 2-4단어
- 다양한 관점 (방법, 비용, 시기, 종류 등)

출력 형식 (번호와 키워드만):
1. 키워드1
2. 키워드2
...
{count}. 키워드{count}
"""

            logger.info(f"Extracting {count} related keywords for: {keyword}")

            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 1000,
                }
            )

            generated_text = self._extract_response_text(response)

            # 키워드 추출
            related_keywords = []
            for line in generated_text.split("\n"):
                line = line.strip()
                # "1. ", "2. " 등의 패턴 제거
                if line and any(line.startswith(f"{i}. ") for i in range(1, count + 1)):
                    kw = line.split(". ", 1)[1] if ". " in line else line
                    related_keywords.append(kw.strip())

            # 정확히 count개 반환
            if len(related_keywords) < count:
                logger.warning(f"Generated only {len(related_keywords)} keywords, expected {count}")

            return related_keywords[:count]

        except Exception as e:
            logger.error(f"Error extracting related keywords: {str(e)}")
            raise

    async def generate_titles_for_keywords(
        self,
        related_keywords: List[str],
        main_keyword: str,
        naver_analysis: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, str]]:
        """
        각 연관 키워드에 대해 제목 1개씩 생성

        Args:
            related_keywords: 연관 키워드 리스트
            main_keyword: 메인 키워드
            naver_analysis: 네이버 검색 분석 결과

        Returns:
            [{keyword: "...", title: "..."}, ...] 형식의 리스트
        """
        try:
            from datetime import datetime
            current_month = datetime.now().month
            season = self._get_current_season(current_month)

            results = []

            for related_kw in related_keywords:
                prompt = f"""다음 키워드에 대해 네이버 카페 글 제목을 1개만 생성해주세요.

메인 키워드: {main_keyword}
연관 키워드: {related_kw}
현재 시점: {datetime.now().year}년 {current_month}월 ({season})

**제목 작성 가이드:**
1. 네이버 카페 글 스타일 (블로그 X)
2. 현재 계절과 시점 반영
3. "{related_kw}"를 자연스럽게 포함
4. 클릭하고 싶게 만드는 제목
5. 20-30자 내외

제목만 출력하세요 (번호나 다른 텍스트 없이):
"""

                response = self.model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": 0.8,
                        "max_output_tokens": 100,
                    }
                )

                title = self._extract_response_text(response)
                # 번호 제거
                if ". " in title:
                    title = title.split(". ", 1)[1]

                results.append({
                    "keyword": related_kw,
                    "title": title
                })

            logger.info(f"Generated {len(results)} titles for related keywords")
            return results

        except Exception as e:
            logger.error(f"Error generating titles for keywords: {str(e)}")
            raise

    def _get_current_season(self, month: int) -> str:
        """현재 계절 반환"""
        if month in [3, 4, 5]:
            return "봄"
        elif month in [6, 7, 8]:
            return "여름"
        elif month in [9, 10, 11]:
            return "가을"
        else:  # 12, 1, 2
            return "겨울"

    def _extract_title_and_content(self, text: str) -> tuple[str, str]:
        """생성된 텍스트에서 제목과 본문 분리"""
        lines = text.strip().split("\n")

        title = ""
        content_lines = []

        for i, line in enumerate(lines):
            line = line.strip()
            if line.startswith("[제목]"):
                title = line.replace("[제목]", "").strip()
            elif title and line:  # 제목을 찾은 후의 내용
                content_lines.extend(lines[i:])
                break

        if not title and lines:
            # 제목 형식이 없으면 첫 줄을 제목으로
            title = lines[0].strip()
            content_lines = lines[1:]

        content = "\n".join(content_lines).strip()

        return title, content
