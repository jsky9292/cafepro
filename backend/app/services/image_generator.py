"""
이미지 생성 서비스 - OpenAI DALL-E 3 사용

OpenAI API를 사용하여 콘텐츠에 맞는 이미지 생성
"""

import os
from typing import Optional, Dict, List
from openai import OpenAI


class ImageGenerator:
    """DALL-E 3를 사용한 이미지 생성"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: OpenAI API 키 (없으면 환경변수에서 가져옴)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable."
            )

        self.client = OpenAI(api_key=self.api_key)

    def generate_image_prompt(
        self, keyword: str, content_title: str, template_type: str
    ) -> str:
        """
        콘텐츠에 맞는 이미지 생성 프롬프트 작성

        Args:
            keyword: 키워드
            content_title: 콘텐츠 제목
            template_type: 템플릿 타입

        Returns:
            이미지 생성 프롬프트
        """
        # 템플릿 타입별 이미지 스타일
        style_map = {
            "price_info": "깔끔한 인포그래픽 스타일, 가격표, 차트",
            "troubleshooting": "문제 해결 단계를 보여주는 일러스트",
            "seasonal": "계절감이 느껴지는 따뜻한 이미지",
            "realtime_news": "긴급 뉴스 스타일, 눈길을 끄는 디자인",
            "beginner_faq": "친근한 일러스트, 질문 말풍선",
            "expert_tips": "전문적이고 신뢰감 있는 이미지",
            "checklist": "체크리스트 형태의 깔끔한 디자인",
            "terminology": "사전 스타일, 용어 설명 이미지",
            "case_study": "실제 사례를 보여주는 사진 스타일",
            "detailed_review": "제품 리뷰 이미지, 별점, 평가",
            "vendor_intro": "회사/업체 소개 이미지",
            "monthly_report": "리포트 스타일, 그래프와 차트",
            "cost_saving": "절약을 강조하는 이미지, 동전, 저금통",
            "versus": "비교 이미지, A vs B 스타일",
            "market_rate": "시장 그래프, 환율 차트",
        }

        style = style_map.get(template_type, "깔끔하고 전문적인 이미지")

        prompt = f"""Create a professional and eye-catching image for a blog post about "{keyword}".

Title: {content_title}
Style: {style}
Theme: Korean cafe/blog post thumbnail

Requirements:
- High quality, professional look
- Suitable for a blog thumbnail (16:9 ratio)
- Clean and modern design
- No text overlay (text will be added separately)
- Relevant to "{keyword}"
- {style}

The image should be visually appealing and make people want to click and read the article."""

        return prompt

    def generate_image(
        self,
        keyword: str,
        content_title: str,
        template_type: str = "guide",
        size: str = "1024x1024",
    ) -> Dict:
        """
        이미지 생성 - DALL-E 3 사용

        Args:
            keyword: 키워드
            content_title: 콘텐츠 제목
            template_type: 템플릿 타입
            size: 이미지 크기 (1024x1024, 1024x1792, 1792x1024)

        Returns:
            생성된 이미지 정보 (url, prompt 등)
        """
        # 이미지 프롬프트 생성
        image_prompt = self.generate_image_prompt(keyword, content_title, template_type)

        try:
            # DALL-E 3 API 호출
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=image_prompt,
                size=size,
                quality="standard",  # "standard" or "hd"
                n=1,  # DALL-E 3는 1개만 생성 가능
            )

            # 생성된 이미지 URL
            image_url = response.data[0].url
            revised_prompt = response.data[0].revised_prompt

            return {
                "success": True,
                "image_url": image_url,
                "prompt": image_prompt,
                "revised_prompt": revised_prompt,
                "size": size,
                "keyword": keyword,
                "model": "dall-e-3",
                "message": "✅ 이미지가 성공적으로 생성되었습니다",
            }

        except Exception as e:
            error_message = str(e)

            # Unsplash 플레이스홀더로 폴백
            fallback_url = self._generate_placeholder_url(keyword, size)

            return {
                "success": False,
                "error": error_message,
                "image_url": fallback_url,
                "prompt": image_prompt,
                "size": size,
                "keyword": keyword,
                "message": "⚠️ AI 이미지 생성 실패, Unsplash 플레이스홀더 사용",
            }

    def _generate_placeholder_url(self, keyword: str, size: str) -> str:
        """
        플레이스홀더 이미지 URL 생성 (Unsplash)

        Args:
            keyword: 키워드
            size: 이미지 크기

        Returns:
            플레이스홀더 이미지 URL
        """
        import urllib.parse

        width, height = size.split("x")
        encoded_keyword = urllib.parse.quote(keyword)

        # Unsplash API 사용 (무료)
        unsplash_url = f"https://source.unsplash.com/{width}x{height}/?{encoded_keyword}"

        return unsplash_url

    def generate_multiple_images(
        self,
        keyword: str,
        content_title: str,
        template_type: str = "guide",
        count: int = 2,
    ) -> List[Dict]:
        """
        여러 이미지 생성 - DALL-E 3로 순차 생성

        Args:
            keyword: 키워드
            content_title: 콘텐츠 제목
            template_type: 템플릿 타입
            count: 생성할 이미지 수 (최대 3개)

        Returns:
            생성된 이미지 리스트
        """
        images = []
        count = min(count, 3)  # 최대 3개로 제한

        for i in range(count):
            # 약간 다른 프롬프트로 다양성 확보
            variations = ["main image", "alternative view", "detailed closeup"]
            variation_text = variations[i] if i < len(variations) else f"variation {i+1}"

            result = self.generate_image(
                keyword=keyword,
                content_title=f"{content_title} ({variation_text})",
                template_type=template_type,
            )
            images.append(result)

            # 성공한 경우만 계속 생성 (실패하면 중단)
            if not result.get("success", False):
                break

        return images
