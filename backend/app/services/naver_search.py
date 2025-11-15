import requests
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class NaverSearchService:
    """네이버 검색 API 서비스"""

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://openapi.naver.com/v1/search"

    def search_blog(
        self,
        keyword: str,
        display: int = 10,
        sort: str = "sim"  # sim(유사도순), date(날짜순)
    ) -> Dict[str, Any]:
        """
        네이버 블로그 검색

        Args:
            keyword: 검색 키워드
            display: 검색 결과 출력 건수 (기본값: 10, 최대: 100)
            sort: 정렬 옵션 (sim: 유사도순, date: 날짜순)

        Returns:
            검색 결과
        """
        try:
            url = f"{self.base_url}/blog.json"
            headers = {
                "X-Naver-Client-Id": self.client_id,
                "X-Naver-Client-Secret": self.client_secret,
            }
            params = {
                "query": keyword,
                "display": display,
                "sort": sort,
            }

            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Blog search successful for keyword: {keyword}")

            return {
                "success": True,
                "keyword": keyword,
                "total": data.get("total", 0),
                "items": data.get("items", []),
            }

        except Exception as e:
            logger.error(f"Blog search error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "keyword": keyword,
            }

    def search_news(
        self,
        keyword: str,
        display: int = 10,
        sort: str = "date"  # sim(유사도순), date(날짜순)
    ) -> Dict[str, Any]:
        """
        네이버 뉴스 검색

        Args:
            keyword: 검색 키워드
            display: 검색 결과 출력 건수
            sort: 정렬 옵션

        Returns:
            검색 결과
        """
        try:
            url = f"{self.base_url}/news.json"
            headers = {
                "X-Naver-Client-Id": self.client_id,
                "X-Naver-Client-Secret": self.client_secret,
            }
            params = {
                "query": keyword,
                "display": display,
                "sort": sort,
            }

            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()

            data = response.json()
            logger.info(f"News search successful for keyword: {keyword}")

            return {
                "success": True,
                "keyword": keyword,
                "total": data.get("total", 0),
                "items": data.get("items", []),
            }

        except Exception as e:
            logger.error(f"News search error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "keyword": keyword,
            }

    def search_cafe(
        self,
        keyword: str,
        display: int = 10,
        sort: str = "sim"  # sim(유사도순), date(날짜순)
    ) -> Dict[str, Any]:
        """
        네이버 카페 검색

        Args:
            keyword: 검색 키워드
            display: 검색 결과 출력 건수
            sort: 정렬 옵션

        Returns:
            검색 결과
        """
        try:
            url = f"{self.base_url}/cafearticle.json"
            headers = {
                "X-Naver-Client-Id": self.client_id,
                "X-Naver-Client-Secret": self.client_secret,
            }
            params = {
                "query": keyword,
                "display": display,
                "sort": sort,
            }

            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Cafe search successful for keyword: {keyword}")

            return {
                "success": True,
                "keyword": keyword,
                "total": data.get("total", 0),
                "items": data.get("items", []),
            }

        except Exception as e:
            logger.error(f"Cafe search error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "keyword": keyword,
            }

    def analyze_keyword(self, keyword: str) -> Dict[str, Any]:
        """
        키워드 분석 - 블로그, 카페, 뉴스 검색 결과를 종합 분석

        Args:
            keyword: 분석할 키워드

        Returns:
            키워드 분석 결과 (검색 상위 노출 글 포함)
        """
        try:
            # 블로그 검색 (관련도순 - 검색 상위 노출)
            blog_top = self.search_blog(keyword, display=20, sort="sim")
            if not blog_top.get("success"):
                logger.warning(f"Blog search failed: {blog_top.get('error')}")

            # 카페 검색 (관련도순 - 검색 상위 노출)
            cafe_top = self.search_cafe(keyword, display=20, sort="sim")
            if not cafe_top.get("success"):
                logger.warning(f"Cafe search failed: {cafe_top.get('error')}")

            # 뉴스 검색 (최신순 - 트렌드 파악)
            news_recent = self.search_news(keyword, display=10, sort="date")
            if not news_recent.get("success"):
                logger.warning(f"News search failed: {news_recent.get('error')}")

            # 분석 결과 생성
            analysis = {
                "keyword": keyword,
                "analyzed_at": datetime.now().isoformat(),
                "blog_count": blog_top.get("total", 0),
                "cafe_count": cafe_top.get("total", 0),
                "news_count": news_recent.get("total", 0),
                "popularity_score": self._calculate_popularity(
                    blog_top.get("total", 0),
                    news_recent.get("total", 0),
                    cafe_top.get("total", 0)
                ),
                # 상위 노출 블로그 (검색 시 위에 뜨는 글)
                "top_blog_posts": [
                    {
                        "title": self._clean_html(item.get("title", "")),
                        "link": item.get("link", ""),
                        "description": self._clean_html(item.get("description", "")),
                        "blogger": item.get("bloggername", ""),
                    }
                    for item in blog_top.get("items", [])[:10]
                ],
                # 상위 노출 카페글 (검색 시 위에 뜨는 글)
                "top_cafe_posts": [
                    {
                        "title": self._clean_html(item.get("title", "")),
                        "link": item.get("link", ""),
                        "description": self._clean_html(item.get("description", "")),
                        "cafe_name": item.get("cafename", ""),
                    }
                    for item in cafe_top.get("items", [])[:10]
                ],
                # 최신 뉴스 (트렌드)
                "recent_news": [
                    {
                        "title": self._clean_html(item.get("title", "")),
                        "link": item.get("link", ""),
                        "description": self._clean_html(item.get("description", "")),
                        "pub_date": item.get("pubDate", ""),
                    }
                    for item in news_recent.get("items", [])[:5]
                ],
                "content_suggestions": self._generate_content_suggestions(
                    blog_top.get("items", []),
                    cafe_top.get("items", []),
                    news_recent.get("items", [])
                ),
            }

            return {
                "success": True,
                "analysis": analysis,
            }

        except Exception as e:
            logger.error(f"Keyword analysis error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
            }

    def _calculate_popularity(self, blog_count: int, news_count: int, cafe_count: int = 0) -> int:
        """
        인기도 점수 계산 (0-100점)

        Args:
            blog_count: 블로그 검색 결과 수
            news_count: 뉴스 검색 결과 수
            cafe_count: 카페 검색 결과 수

        Returns:
            인기도 점수 (0-100)
        """
        # 가중치 적용: 카페 > 블로그 > 뉴스
        weighted_total = (cafe_count * 1.5) + blog_count + (news_count * 2)

        # 로그 스케일로 점수 계산 (0-100)
        import math
        if weighted_total <= 0:
            return 0
        elif weighted_total >= 10000000:
            return 100
        else:
            score = (math.log10(weighted_total + 1) / math.log10(10000000)) * 100
            return int(min(100, max(0, score)))

    def _clean_html(self, text: str) -> str:
        """HTML 태그 제거"""
        import re
        text = re.sub(r"<[^>]+>", "", text)
        text = text.replace("&quot;", '"').replace("&amp;", "&")
        text = text.replace("&lt;", "<").replace("&gt;", ">")
        return text.strip()

    def _generate_content_suggestions(
        self,
        blog_items: List[Dict],
        cafe_items: List[Dict],
        news_items: List[Dict]
    ) -> List[str]:
        """
        블로그/카페/뉴스 제목에서 콘텐츠 아이디어 추출

        Args:
            blog_items: 블로그 검색 결과 (상위 노출)
            cafe_items: 카페 검색 결과 (상위 노출)
            news_items: 뉴스 검색 결과 (최신순)

        Returns:
            콘텐츠 제안 목록
        """
        suggestions = []

        # 블로그 상위 노출 글 패턴
        blog_titles = [self._clean_html(item.get("title", "")) for item in blog_items[:5]]

        # 카페 상위 노출 글 패턴
        cafe_titles = [self._clean_html(item.get("title", "")) for item in cafe_items[:5]]

        # 뉴스 최신 트렌드
        news_titles = [self._clean_html(item.get("title", "")) for item in news_items[:3]]

        # 콘텐츠 제안 생성
        if blog_titles:
            suggestions.append(f"💡 인기 블로그 주제: {blog_titles[0]}")

        if cafe_titles:
            suggestions.append(f"💬 인기 카페 주제: {cafe_titles[0]}")

        if news_titles:
            suggestions.append(f"📰 최신 트렌드: {news_titles[0]}")

        # 콘텐츠 유형 제안
        if any("가격" in title or "비용" in title for title in blog_titles):
            suggestions.append("💰 가격 정보 콘텐츠가 인기입니다")

        if any("방법" in title or "설치" in title for title in blog_titles):
            suggestions.append("🔧 가이드/방법 콘텐츠를 작성하세요")

        if any("추천" in title or "best" in title.lower() for title in blog_titles):
            suggestions.append("⭐ 추천/리뷰 콘텐츠가 효과적입니다")

        if any("2024" in title or "2025" in title for title in blog_titles):
            suggestions.append("📅 최신 연도 정보를 포함하세요")

        return suggestions[:5]  # 최대 5개
