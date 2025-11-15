import re
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class QualityChecker:
    """네이버 카페 콘텐츠 품질 검증 시스템"""

    def __init__(
        self,
        min_length: int = 200,
        max_length: int = 800,
        min_keyword_density: float = 1.0,
        max_keyword_density: float = 3.0,
        quality_threshold: int = 70,
    ):
        self.min_length = min_length
        self.max_length = max_length
        self.min_keyword_density = min_keyword_density
        self.max_keyword_density = max_keyword_density
        self.quality_threshold = quality_threshold

    def check_quality(
        self,
        title: str,
        content: str,
        keyword: str,
    ) -> Dict[str, Any]:
        """
        콘텐츠 품질 검증

        Returns:
            품질 점수 및 상세 분석 결과
        """
        scores = {}

        # 1. 길이 체크 (20점)
        scores["length"] = self._check_length(content)

        # 2. 키워드 밀도 (20점)
        keyword_density = self._calculate_keyword_density(content, keyword)
        scores["keyword_density"] = self._check_keyword_density(keyword_density)

        # 3. 가독성 (20점)
        scores["readability"] = self._check_readability(content)

        # 4. 구조 (20점)
        scores["structure"] = self._check_structure(content)

        # 5. 스팸 패턴 체크 (20점)
        scores["spam_check"] = self._check_spam_patterns(content)

        # 총점 계산
        total_score = sum(scores.values())

        # 상세 정보
        character_count = len(content.replace(" ", "").replace("\n", ""))

        result = {
            "total_score": total_score,
            "scores": scores,
            "character_count": character_count,
            "keyword_density": keyword_density,
            "passed": total_score >= self.quality_threshold,
            "issues": self._identify_issues(scores, character_count, keyword_density),
        }

        logger.info(f"Quality check completed. Score: {total_score}/100")

        return result

    def _check_length(self, content: str) -> float:
        """길이 체크 (20점)"""
        char_count = len(content.replace(" ", "").replace("\n", ""))

        if self.min_length <= char_count <= self.max_length:
            return 20.0
        elif char_count < self.min_length:
            # 너무 짧음: 비율에 따라 감점
            ratio = char_count / self.min_length
            return 20.0 * ratio
        else:
            # 너무 김: 크게 감점하지 않음
            excess = char_count - self.max_length
            if excess < 500:
                return 15.0
            else:
                return 10.0

    def _calculate_keyword_density(self, content: str, keyword: str) -> float:
        """키워드 밀도 계산 (%)"""
        # 공백 제거한 전체 글자 수
        total_chars = len(content.replace(" ", "").replace("\n", ""))

        if total_chars == 0:
            return 0.0

        # 키워드 등장 횟수
        keyword_count = content.lower().count(keyword.lower())

        # 키워드 글자 수
        keyword_chars = len(keyword.replace(" ", "")) * keyword_count

        # 밀도 계산
        density = (keyword_chars / total_chars) * 100

        return round(density, 2)

    def _check_keyword_density(self, density: float) -> float:
        """키워드 밀도 체크 (20점)"""
        if self.min_keyword_density <= density <= self.max_keyword_density:
            return 20.0
        elif density < self.min_keyword_density:
            # 키워드가 적음
            ratio = density / self.min_keyword_density
            return 20.0 * ratio
        else:
            # 키워드가 많음 (스팸 의심)
            excess = density - self.max_keyword_density
            if excess < 2.0:
                return 15.0
            elif excess < 5.0:
                return 10.0
            else:
                return 5.0

    def _check_readability(self, content: str) -> float:
        """가독성 체크 (20점) - 카페 특성 반영"""
        score = 20.0

        lines = content.split("\n")
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]

        # 평균 문장 길이 (카페는 짧은 문장 선호)
        sentences = re.split(r'[.!?]\s+', content)
        if sentences:
            avg_sentence_length = sum(len(s) for s in sentences) / len(sentences)
            if avg_sentence_length > 100:  # 카페는 100자 이상이면 김
                score -= 5.0

        # 단락 구분 완화 (카페 글은 짧아서 2개도 OK)
        if len(paragraphs) < 2:
            score -= 3.0

        # 줄바꿈 적절성 완화 (짧은 글도 OK)
        if len(lines) < 3:
            score -= 3.0

        return max(0.0, score)

    def _check_structure(self, content: str) -> float:
        """구조 체크 (20점) - 카페 특성 반영"""
        score = 20.0

        # 카페는 구조화가 필수는 아님 (대화체도 OK)
        has_numbering = bool(re.search(r'^[0-9]+\.', content, re.MULTILINE))
        has_bullets = bool(re.search(r'^[-*]\s', content, re.MULTILINE))
        has_sections = bool(re.search(r'^#{1,3}\s', content, re.MULTILINE))

        # 구조화 요소가 있으면 보너스, 없어도 큰 감점 안 함
        if not (has_numbering or has_bullets or has_sections):
            score -= 5.0  # 완화 (10 → 5)

        # 단락 구분 완화
        paragraphs = [p for p in content.split("\n\n") if p.strip()]
        if len(paragraphs) < 1:  # 최소 1개만 있어도 OK
            score -= 3.0

        return max(0.0, score)

    def _check_spam_patterns(self, content: str) -> float:
        """스팸 패턴 체크 (20점) - 카페 특성 반영"""
        score = 20.0

        # 전화번호 패턴 (여전히 스팸 의심)
        phone_pattern = r'0\d{1,2}-?\d{3,4}-?\d{4}'
        if re.search(phone_pattern, content):
            score -= 10.0

        # URL 과다 체크 완화 (카페는 정보 공유 목적 URL 허용)
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, content)
        if len(urls) >= 5:  # 5개 이상일 때만 감점
            score -= 5.0

        # 이모티콘 허용 범위 증가 (카페는 친근함 중요)
        emoji_pattern = r'[😀-🙏🌀-🗿🚀-🛿]'
        emojis = re.findall(emoji_pattern, content)
        if len(emojis) > 15:  # 15개 넘을 때만 감점
            score -= 5.0

        # 같은 단어 과도한 반복 (완화)
        words = content.split()
        if words:
            from collections import Counter
            word_counts = Counter(words)
            max_count = max(word_counts.values())
            if max_count > len(words) * 0.15:  # 15% 이상 반복
                score -= 5.0

        return max(0.0, score)

    def _identify_issues(
        self, scores: Dict[str, float], char_count: int, keyword_density: float
    ) -> list[str]:
        """개선이 필요한 항목 식별"""
        issues = []

        if scores["length"] < 15:
            if char_count < self.min_length:
                issues.append(f"글자수가 부족합니다 ({char_count}자 / 최소 {self.min_length}자)")
            else:
                issues.append(f"글자수가 너무 많습니다 ({char_count}자 / 최대 {self.max_length}자)")

        if scores["keyword_density"] < 15:
            if keyword_density < self.min_keyword_density:
                issues.append(
                    f"키워드 밀도가 낮습니다 ({keyword_density}% / 권장 {self.min_keyword_density}-{self.max_keyword_density}%)"
                )
            else:
                issues.append(
                    f"키워드가 너무 많습니다 ({keyword_density}% / 권장 {self.min_keyword_density}-{self.max_keyword_density}%)"
                )

        if scores["readability"] < 15:
            issues.append("가독성 개선이 필요합니다 (문장 길이, 단락 구분)")

        if scores["structure"] < 15:
            issues.append("구조화 개선이 필요합니다 (소제목, 번호 매기기 등)")

        if scores["spam_check"] < 15:
            issues.append("스팸 패턴이 감지되었습니다 (전화번호, URL, 반복 등)")

        return issues
