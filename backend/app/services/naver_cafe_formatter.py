"""
네이버 카페 글쓰기 포맷터

네이버 카페의 글쓰기 규칙과 스타일에 맞게 콘텐츠 포맷팅
"""

from typing import Dict, Optional


class NaverCafeFormatter:
    """네이버 카페 글쓰기 포맷 적용"""

    # 템플릿 타입별 카테고리 태그
    CATEGORY_TAGS = {
        "price_info": "[정보]",
        "troubleshooting": "[질문해결]",
        "seasonal": "[추천]",
        "realtime_news": "[뉴스]",
        "beginner_faq": "[질문답변]",
        "expert_tips": "[팁]",
        "checklist": "[정보]",
        "terminology": "[용어정리]",
        "case_study": "[후기]",
        "detailed_review": "[리뷰]",
        "vendor_intro": "[추천]",
        "monthly_report": "[정보]",
        "cost_saving": "[팁]",
        "versus": "[비교]",
        "market_rate": "[시세]",
        "guide": "[가이드]",
        "review": "[후기]",
        "comparison": "[비교]",
        "qna": "[질문답변]",
        "news": "[뉴스]",
    }

    # 템플릿 타입별 대표 이모지
    TEMPLATE_EMOJIS = {
        "price_info": "💰",
        "troubleshooting": "🔧",
        "seasonal": "🌸",
        "realtime_news": "📰",
        "beginner_faq": "❓",
        "expert_tips": "💡",
        "checklist": "✅",
        "terminology": "📖",
        "case_study": "📝",
        "detailed_review": "⭐",
        "vendor_intro": "🏢",
        "monthly_report": "📊",
        "cost_saving": "💸",
        "versus": "⚖️",
        "market_rate": "📈",
        "guide": "📌",
        "review": "✨",
        "comparison": "🔍",
        "qna": "💬",
        "news": "🔔",
    }

    def format_title(self, title: str, template_type: str) -> str:
        """
        네이버 카페 스타일 제목 생성

        Args:
            title: 원본 제목
            template_type: 템플릿 타입

        Returns:
            포맷팅된 제목
        """
        tag = self.CATEGORY_TAGS.get(template_type, "[정보]")
        emoji = self.TEMPLATE_EMOJIS.get(template_type, "📌")

        # 제목에서 이모지 제거 (있다면)
        clean_title = title

        # 네이버 카페 형식: [카테고리] 제목 이모지
        formatted_title = f"{tag} {clean_title} {emoji}"

        return formatted_title

    def format_content(
        self,
        content: str,
        template_type: str,
        keyword: str,
        add_greeting: bool = False,  # 기본값 False로 변경 (글자수 제한)
        add_closing: bool = False,   # 기본값 False로 변경 (글자수 제한)
    ) -> str:
        """
        네이버 카페 스타일 본문 생성

        Args:
            content: 원본 콘텐츠
            template_type: 템플릿 타입
            keyword: 키워드
            add_greeting: 인사말 추가 여부
            add_closing: 마무리 추가 여부

        Returns:
            포맷팅된 본문
        """
        sections = []

        # 1. 인사말 (선택)
        if add_greeting:
            greeting = self._get_greeting(template_type)
            sections.append(greeting)
            sections.append(self._divider())

        # 2. 본문 (간단하게, 구분선 최소화)
        formatted_content = content  # 원본 그대로 사용 (글자수 제한 위해)
        sections.append(formatted_content)

        # 3. 마무리 인사 (선택)
        if add_closing:
            sections.append(self._divider())
            closing = self._get_closing(template_type)
            sections.append(closing)

        # 4. 해시태그 (글자수 제한을 위해 제거)
        # sections.append(self._divider())
        # hashtags = self._generate_hashtags(keyword, template_type)
        # sections.append(hashtags)

        return "\n\n".join(sections)

    def _get_greeting(self, template_type: str) -> str:
        """인사말 생성"""
        greetings = {
            "price_info": "안녕하세요, 카페 회원님들! 😊\n오늘은 유용한 가격 정보를 가져왔어요.",
            "troubleshooting": "안녕하세요! 👋\n많은 분들이 궁금해하시는 문제 해결법을 정리해봤습니다.",
            "seasonal": "안녕하세요, 회원님들! 🌟\n계절에 딱 맞는 추천 정보 공유드립니다.",
            "realtime_news": "안녕하세요! 🔥\n실시간으로 올라온 중요한 소식 전해드립니다.",
            "beginner_faq": "안녕하세요! 💚\n초보자분들이 자주 물어보시는 질문들을 모아봤어요.",
            "expert_tips": "안녕하세요! 전문가 팁 공유드립니다. 💼",
            "detailed_review": "안녕하세요! 실제 사용 후기 남깁니다. ⭐",
            "versus": "안녕하세요! 꼼꼼한 비교 분석 들고왔습니다. 🔍",
        }

        return greetings.get(
            template_type, "안녕하세요, 카페 회원님들! 😊\n유용한 정보 공유드립니다."
        )

    def _get_closing(self, template_type: str) -> str:
        """마무리 인사"""
        closings = {
            "price_info": "📌 도움이 되셨다면 공감 꾹! 부탁드립니다.\n더 궁금하신 점은 댓글로 남겨주세요!",
            "troubleshooting": "🔧 문제 해결에 도움이 되셨기를 바랍니다!\n추가 질문은 댓글로 남겨주세요.",
            "review": "⭐ 실제 사용 후기였습니다.\n궁금하신 점 있으시면 댓글 남겨주세요!",
            "expert_tips": "💡 오늘도 유익한 정보 되셨길 바랍니다.\n다음에 더 좋은 팁으로 찾아뵐게요!",
        }

        return closings.get(
            template_type,
            "📌 도움이 되셨다면 공감과 댓글 부탁드립니다.\n좋은 하루 보내세요! 😊",
        )

    def _format_body(self, content: str) -> str:
        """본문 포맷팅"""
        # 짧은 문단으로 나누기
        paragraphs = content.split("\n\n")

        formatted_paragraphs = []
        for para in paragraphs:
            # 빈 문단 제거
            if not para.strip():
                continue

            # 제목/소제목 강조 (##로 시작하는 경우)
            if para.strip().startswith("#"):
                para = para.replace("##", "").strip()
                para = f"━━━━━━━━━━━━━━━━\n📍 {para}\n━━━━━━━━━━━━━━━━"

            # 리스트 항목 강조
            lines = para.split("\n")
            formatted_lines = []
            for line in lines:
                line = line.strip()
                if line.startswith("-"):
                    line = line.replace("-", "▶️", 1)
                elif line.startswith("*"):
                    line = line.replace("*", "✔️", 1)
                elif line.startswith("1.") or line.startswith("2.") or line.startswith("3."):
                    # 숫자 리스트에 이모지 추가
                    line = f"🔸 {line}"

                formatted_lines.append(line)

            formatted_paragraphs.append("\n".join(formatted_lines))

        return "\n\n".join(formatted_paragraphs)

    def _divider(self) -> str:
        """구분선"""
        return "─" * 30

    def _generate_hashtags(self, keyword: str, template_type: str) -> str:
        """해시태그 생성"""
        # 키워드에서 주요 단어 추출
        words = keyword.split()

        # 기본 해시태그
        tags = [f"#{word}" for word in words[:3]]

        # 템플릿별 추가 태그
        template_tags = {
            "price_info": ["#가격정보", "#시세"],
            "troubleshooting": ["#문제해결", "#AS"],
            "seasonal": ["#계절추천", "#시즌정보"],
            "beginner_faq": ["#초보", "#질문답변"],
            "expert_tips": ["#전문가팁", "#노하우"],
            "review": ["#후기", "#사용후기"],
        }

        extra_tags = template_tags.get(template_type, ["#정보공유", "#팁"])
        tags.extend(extra_tags)

        return " ".join(tags)

    def format_with_images(
        self,
        title: str,
        content: str,
        template_type: str,
        keyword: str,
        image_urls: list = None,
    ) -> Dict:
        """
        이미지 포함 네이버 카페 글 생성

        Args:
            title: 제목
            content: 본문
            template_type: 템플릿 타입
            keyword: 키워드
            image_urls: 이미지 URL 리스트

        Returns:
            포맷팅된 제목, 본문, 이미지 위치 정보
        """
        formatted_title = self.format_title(title, template_type)
        formatted_content = self.format_content(content, template_type, keyword)

        # 이미지 삽입 위치 표시
        if image_urls:
            content_parts = formatted_content.split(self._divider())

            # 첫 번째 이미지는 본문 시작 후
            if len(image_urls) >= 1:
                content_parts.insert(2, f"\n[이미지1: {image_urls[0]}]\n")

            # 두 번째 이미지는 중간
            if len(image_urls) >= 2 and len(content_parts) > 4:
                mid_point = len(content_parts) // 2
                content_parts.insert(mid_point, f"\n[이미지2: {image_urls[1]}]\n")

            # 세 번째 이미지는 마무리 전
            if len(image_urls) >= 3:
                content_parts.insert(-2, f"\n[이미지3: {image_urls[2]}]\n")

            formatted_content = self._divider().join(content_parts)

        return {
            "title": formatted_title,
            "content": formatted_content,
            "image_urls": image_urls or [],
            "image_count": len(image_urls) if image_urls else 0,
            "formatted": True,
        }
