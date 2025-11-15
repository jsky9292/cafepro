import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { cafesApi, keywordsApi, contentsApi } from '@/services/api'
import { ContentType } from '@/types'
import { Sparkles, Copy, Check, TrendingUp, Search } from 'lucide-react'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function ContentGenerator() {
  const queryClient = useQueryClient()
  const [cafeId, setCafeId] = useState<number>(0)
  const [keywordId, setKeywordId] = useState<number | undefined>()
  const [keywordText, setKeywordText] = useState('')
  const [contentType, setContentType] = useState<ContentType>(ContentType.GUIDE)
  const [additionalInstructions, setAdditionalInstructions] = useState('')
  const [generatedContents, setGeneratedContents] = useState<any[]>([])
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null)
  const [keywordAnalysis, setKeywordAnalysis] = useState<any>(null)
  const [analyzingKeyword, setAnalyzingKeyword] = useState(false)
  const [relatedTitles, setRelatedTitles] = useState<{keyword: string, title: string}[]>([])
  const [generatingTitles, setGeneratingTitles] = useState(false)
  const [generatingForTitle, setGeneratingForTitle] = useState<string | null>(null)
  const [selectedTitleForModal, setSelectedTitleForModal] = useState<{keyword: string, title: string} | null>(null)
  const [modalContentType, setModalContentType] = useState<ContentType>(ContentType.GUIDE)
  const [cafeRole, setCafeRole] = useState<string>('member')

  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const { data: keywords } = useQuery({
    queryKey: ['keywords', cafeId],
    queryFn: () => keywordsApi.list({ cafe_id: cafeId, is_active: true }).then((res) => res.data),
    enabled: cafeId > 0,
  })

  const generateMutation = useMutation({
    mutationFn: (data: any) => contentsApi.generate(data),
    onSuccess: (response) => {
      setGeneratedContents(prev => [response.data, ...prev])
      queryClient.invalidateQueries({ queryKey: ['contents'] })
    },
  })

  const handleGenerate = () => {
    if (!cafeId) {
      alert('카페를 선택해주세요')
      return
    }

    // 네이버 분석 결과가 있으면 함께 전달
    const requestData: any = {
      cafe_id: cafeId,
      keyword_id: keywordId,
      keyword_text: keywordText || undefined,
      content_type: contentType,
      additional_instructions: additionalInstructions || undefined,
    }

    // 네이버 분석 결과 추가
    if (keywordAnalysis) {
      requestData.naver_analysis = keywordAnalysis
    }

    generateMutation.mutate(requestData)
  }

  const handleCopy = (content: any, index: number) => {
    const text = `${content.title}\n\n${content.content}`
    navigator.clipboard.writeText(text)
    setCopiedIndex(index)
    setTimeout(() => setCopiedIndex(null), 2000)
  }

  const handleAnalyzeKeyword = async () => {
    const keyword = keywordText || keywords?.find(k => k.id === keywordId)?.keyword

    if (!keyword) {
      alert('분석할 키워드를 선택하거나 입력해주세요')
      return
    }

    setAnalyzingKeyword(true)
    setGeneratingTitles(true)
    try {
      // 1단계: 키워드 분석
      const analysisResponse = await axios.post(`${API_BASE_URL}/keyword-analysis/analyze`, {
        keyword: keyword
      })
      setKeywordAnalysis(analysisResponse.data)

      // 2단계: 연관 키워드 기반 제목 10개 생성
      const titlesResponse = await axios.post(`${API_BASE_URL}/keyword-analysis/generate-related-titles`, {
        keyword: keyword,
        count: 10,
        naver_analysis: analysisResponse.data
      })

      setRelatedTitles(titlesResponse.data.titles || [])
    } catch (error: any) {
      console.error('키워드 분석 실패:', error)
      alert(`키워드 분석 실패: ${error.response?.data?.detail || error.message}`)
    } finally {
      setAnalyzingKeyword(false)
      setGeneratingTitles(false)
    }
  }

  const handleGenerateForTitle = async (titleData: {keyword: string, title: string}) => {
    if (!cafeId) {
      alert('카페를 선택해주세요')
      return
    }

    setGeneratingForTitle(titleData.title)
    try {
      const requestData: any = {
        cafe_id: cafeId,
        keyword_text: titleData.keyword,
        content_type: contentType,
        additional_instructions: `제목: ${titleData.title}`,
      }

      // 네이버 분석 결과 추가
      if (keywordAnalysis) {
        requestData.naver_analysis = keywordAnalysis
      }

      const response = await contentsApi.generate(requestData)
      setGeneratedContents(prev => [response.data, ...prev])
      queryClient.invalidateQueries({ queryKey: ['contents'] })
    } catch (error: any) {
      console.error('콘텐츠 생성 실패:', error)
      alert(`콘텐츠 생성 실패: ${error.response?.data?.detail || error.message}`)
    } finally {
      setGeneratingForTitle(null)
    }
  }

  // 자동으로 첫 번째 카페 선택
  if (cafes && cafes.length > 0 && cafeId === 0) {
    setCafeId(cafes[0].id)
  }

  const contentTypeLabels = {
    [ContentType.GUIDE]: '가이드형',
    [ContentType.REVIEW]: '후기/사례형',
    [ContentType.COMPARISON]: '비교/분석형',
    [ContentType.QNA]: '질문/답변형',
    [ContentType.NEWS]: '뉴스/트렌드형',
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">콘텐츠 생성</h1>
        <p className="text-gray-600 mt-2">AI로 고품질 콘텐츠를 자동 생성하세요</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* 입력 폼 */}
        <div className="bg-white rounded-lg shadow p-6 max-h-[calc(100vh-12rem)] overflow-y-auto">
          <h2 className="text-lg font-semibold mb-4">생성 설정</h2>

          {/* 카페 선택 */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">카페</label>
            <select
              value={cafeId}
              onChange={(e) => setCafeId(Number(e.target.value))}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value={0}>카페 선택</option>
              {cafes?.map((cafe) => (
                <option key={cafe.id} value={cafe.id}>
                  {cafe.name}
                </option>
              ))}
            </select>
          </div>

          {/* 키워드 입력 및 분석 */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">키워드</label>

            {/* 기존 키워드 선택 (있는 경우) */}
            {keywords && keywords.length > 0 && (
              <select
                value={keywordId || ''}
                onChange={(e) => {
                  const value = e.target.value
                  if (value) {
                    setKeywordId(Number(value))
                    const selectedKeyword = keywords.find(k => k.id === Number(value))
                    setKeywordText(selectedKeyword?.keyword || '')
                  } else {
                    setKeywordId(undefined)
                  }
                }}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent mb-2"
              >
                <option value="">또는 아래에 직접 입력하세요</option>
                {keywords.map((keyword) => (
                  <option key={keyword.id} value={keyword.id}>
                    {keyword.keyword} (우선순위: {keyword.priority})
                  </option>
                ))}
              </select>
            )}

            {/* 직접 입력란 (항상 표시) */}
            <div className="flex gap-2">
              <input
                type="text"
                value={keywordText}
                onChange={(e) => {
                  setKeywordText(e.target.value)
                  setKeywordId(undefined) // 직접 입력하면 선택 해제
                }}
                placeholder="분석할 키워드를 입력하세요 (예: 에어컨 설치)"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <button
                onClick={handleAnalyzeKeyword}
                disabled={analyzingKeyword || !keywordText.trim()}
                className="flex items-center gap-2 px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                <Search className="w-4 h-4" />
                {analyzingKeyword ? '분석 중...' : generatingTitles ? '제목 생성 중...' : '분석 + 제목 생성'}
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              키워드를 입력하고 버튼을 클릭하면 네이버 API로 트렌드를 분석하고, 연관 키워드 기반 제목 10개를 자동 생성합니다
            </p>
          </div>

          {/* 키워드 분석 결과 */}
          {keywordAnalysis && (
            <div className="mb-4 p-4 bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg">
              <div className="flex items-center gap-2 mb-3">
                <TrendingUp className="w-5 h-5 text-green-600" />
                <h3 className="font-semibold text-gray-800">네이버 검색 분석 결과</h3>
              </div>

              <div className="space-y-3">
                {/* 인기도 점수 */}
                <div className="flex items-center justify-between p-3 bg-white rounded-lg">
                  <span className="text-sm text-gray-700">인기도 점수</span>
                  <span className="text-xl font-bold text-green-600">
                    {keywordAnalysis.popularity_score}점
                  </span>
                </div>

                {/* 검색 결과 수 */}
                <div className="grid grid-cols-3 gap-2">
                  <div className="p-2 bg-white rounded text-center">
                    <div className="text-xs text-gray-600">블로그</div>
                    <div className="text-lg font-bold text-blue-600">
                      {keywordAnalysis.blog_count?.toLocaleString() || 0}
                    </div>
                  </div>
                  <div className="p-2 bg-white rounded text-center">
                    <div className="text-xs text-gray-600">카페</div>
                    <div className="text-lg font-bold text-orange-600">
                      {keywordAnalysis.cafe_count?.toLocaleString() || 0}
                    </div>
                  </div>
                  <div className="p-2 bg-white rounded text-center">
                    <div className="text-xs text-gray-600">뉴스</div>
                    <div className="text-lg font-bold text-purple-600">
                      {keywordAnalysis.news_count?.toLocaleString() || 0}
                    </div>
                  </div>
                </div>

                {/* 콘텐츠 추천 */}
                {keywordAnalysis.content_suggestions && keywordAnalysis.content_suggestions.length > 0 && (
                  <div className="p-3 bg-white rounded-lg">
                    <div className="text-xs font-medium text-gray-700 mb-2">💡 AI 추천</div>
                    <div className="space-y-1">
                      {keywordAnalysis.content_suggestions.map((suggestion: string, idx: number) => (
                        <div key={idx} className="text-xs text-gray-600">
                          {suggestion}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 상위 노출 블로그 (검색 결과 상위) */}
                {keywordAnalysis.top_blog_posts && keywordAnalysis.top_blog_posts.length > 0 && (
                  <div className="p-3 bg-white rounded-lg">
                    <div className="text-xs font-medium text-gray-700 mb-2">🔥 검색 상위 블로그</div>
                    <div className="space-y-2 max-h-40 overflow-y-auto">
                      {keywordAnalysis.top_blog_posts.slice(0, 5).map((post: any, idx: number) => (
                        <a
                          key={idx}
                          href={post.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-xs text-blue-600 hover:underline hover:bg-blue-50 p-1 rounded"
                        >
                          {idx + 1}. {post.title}
                        </a>
                      ))}
                    </div>
                  </div>
                )}

                {/* 상위 노출 카페글 (검색 결과 상위) */}
                {keywordAnalysis.top_cafe_posts && keywordAnalysis.top_cafe_posts.length > 0 && (
                  <div className="p-3 bg-white rounded-lg">
                    <div className="text-xs font-medium text-gray-700 mb-2">💬 검색 상위 카페</div>
                    <div className="space-y-2 max-h-40 overflow-y-auto">
                      {keywordAnalysis.top_cafe_posts.slice(0, 5).map((post: any, idx: number) => (
                        <a
                          key={idx}
                          href={post.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-xs text-orange-600 hover:underline hover:bg-orange-50 p-1 rounded"
                        >
                          {idx + 1}. {post.title} <span className="text-gray-500">({post.cafe_name})</span>
                        </a>
                      ))}
                    </div>
                  </div>
                )}

                {/* 최신 뉴스 */}
                {keywordAnalysis.recent_news && keywordAnalysis.recent_news.length > 0 && (
                  <div className="p-3 bg-white rounded-lg">
                    <div className="text-xs font-medium text-gray-700 mb-2">📰 최신 뉴스</div>
                    <div className="space-y-2 max-h-40 overflow-y-auto">
                      {keywordAnalysis.recent_news.map((news: any, idx: number) => (
                        <a
                          key={idx}
                          href={news.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-xs text-purple-600 hover:underline hover:bg-purple-50 p-1 rounded"
                        >
                          {idx + 1}. {news.title}
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* 연관 키워드 제목 목록 */}
          {relatedTitles && relatedTitles.length > 0 && (
            <div className="mb-4 p-4 bg-gradient-to-r from-purple-50 to-pink-50 border border-purple-200 rounded-lg">
              <div className="flex items-center gap-2 mb-3">
                <Sparkles className="w-5 h-5 text-purple-600" />
                <h3 className="font-semibold text-gray-800">연관 키워드 기반 제목 ({relatedTitles.length}개)</h3>
              </div>

              <div className="space-y-2 max-h-64 overflow-y-auto">
                {relatedTitles.map((titleData, idx) => (
                  <div key={idx} className="flex items-center gap-2 p-3 bg-white rounded-lg">
                    <div className="flex-1">
                      <div className="text-xs text-gray-500 mb-1">키워드: {titleData.keyword}</div>
                      <div className="text-sm font-medium text-gray-800">{titleData.title}</div>
                    </div>
                    <button
                      onClick={() => {
                        setSelectedTitleForModal(titleData)
                        setModalContentType(contentType)
                      }}
                      disabled={generatingForTitle === titleData.title}
                      className="px-4 py-2 bg-purple-600 text-white text-sm rounded-lg hover:bg-purple-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors whitespace-nowrap"
                    >
                      {generatingForTitle === titleData.title ? '생성 중...' : '글쓰기'}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* 결과 미리보기 */}
        <div className="bg-white rounded-lg shadow p-6 max-h-[calc(100vh-12rem)] overflow-y-auto">
          <div className="mb-4">
            <h2 className="text-lg font-semibold">생성 결과 ({generatedContents.length}개)</h2>
          </div>

          {generatedContents.length > 0 ? (
            <div className="space-y-4">
              {generatedContents.map((content, index) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg bg-gradient-to-br from-white to-gray-50">
                  {/* 헤더 */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-white bg-purple-600 rounded-full w-6 h-6 flex items-center justify-center">
                        {index + 1}
                      </span>
                      <span className="text-xs text-gray-500">
                        {new Date(content.created_at).toLocaleString('ko-KR')}
                      </span>
                    </div>
                    <button
                      onClick={() => handleCopy(content, index)}
                      className="flex items-center gap-1 px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                    >
                      {copiedIndex === index ? (
                        <>
                          <Check className="w-3 h-3" />
                          복사됨
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" />
                          복사
                        </>
                      )}
                    </button>
                  </div>

                  {/* 품질 점수 */}
                  <div className="mb-3 p-3 bg-blue-50 rounded-lg">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-medium text-gray-700">품질 점수</span>
                      <span className="text-lg font-bold text-blue-600">
                        {content.quality_score.toFixed(1)}점
                      </span>
                    </div>
                    <div className="text-xs text-gray-600 mt-1">
                      글자수: {content.character_count}자 | 키워드 밀도: {content.keyword_density.toFixed(2)}%
                    </div>
                  </div>

                  {/* 제목 */}
                  <div className="mb-3">
                    <h3 className="text-xs font-medium text-gray-500 mb-1">제목</h3>
                    <p className="text-base font-bold text-gray-800">{content.title}</p>
                  </div>

                  {/* 본문 */}
                  <div>
                    <h3 className="text-xs font-medium text-gray-500 mb-1">본문</h3>
                    <div className="p-3 bg-white border border-gray-200 rounded-lg max-h-48 overflow-y-auto">
                      <pre className="whitespace-pre-wrap text-xs text-gray-700">
                        {content.content}
                      </pre>
                    </div>
                  </div>

                  {/* 상태 */}
                  <div className="mt-3 flex items-center gap-2">
                    <span className="text-xs text-gray-500">상태:</span>
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${
                        content.status === 'ready'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}
                    >
                      {content.status === 'ready' ? '발행 준비 완료' : '초안'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              <p>생성된 콘텐츠가 여기에 표시됩니다</p>
            </div>
          )}
        </div>
      </div>

      {/* 글쓰기 모달 */}
      {selectedTitleForModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full p-6">
            <div className="flex items-start justify-between mb-4">
              <h2 className="text-xl font-bold text-gray-800">콘텐츠 생성</h2>
              <button
                onClick={() => setSelectedTitleForModal(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                ✕
              </button>
            </div>

            <div className="mb-6">
              <div className="bg-purple-50 p-4 rounded-lg mb-4">
                <div className="text-xs text-gray-600 mb-1">키워드</div>
                <div className="text-sm font-medium text-purple-700 mb-2">
                  {selectedTitleForModal.keyword}
                </div>
                <div className="text-xs text-gray-600 mb-1">제목</div>
                <div className="text-base font-bold text-gray-800">
                  {selectedTitleForModal.title}
                </div>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    작성자 역할
                  </label>
                  <select
                    value={cafeRole}
                    onChange={(e) => setCafeRole(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  >
                    <option value="member">일반 회원 (친근한 대화체)</option>
                    <option value="staff">카페 스텝 (도움주는 선배 느낌)</option>
                    <option value="admin">관리자 (공식적/신뢰감)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    콘텐츠 타입
                  </label>
                  <select
                    value={modalContentType}
                    onChange={(e) => setModalContentType(e.target.value as ContentType)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  >
                    {Object.entries(contentTypeLabels).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setSelectedTitleForModal(null)}
                className="flex-1 px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                취소
              </button>
              <button
                onClick={async () => {
                  if (!cafeId) {
                    alert('카페를 선택해주세요')
                    return
                  }

                  setGeneratingForTitle(selectedTitleForModal.title)
                  setSelectedTitleForModal(null)

                  try {
                    const requestData: any = {
                      cafe_id: cafeId,
                      keyword_text: selectedTitleForModal.keyword,
                      content_type: modalContentType,
                      additional_instructions: `제목: ${selectedTitleForModal.title}`,
                      cafe_role: cafeRole,
                    }

                    if (keywordAnalysis) {
                      requestData.naver_analysis = keywordAnalysis
                    }

                    const response = await contentsApi.generate(requestData)
                    setGeneratedContents(prev => [response.data, ...prev])
                    queryClient.invalidateQueries({ queryKey: ['contents'] })
                  } catch (error: any) {
                    console.error('콘텐츠 생성 실패:', error)
                    alert(`콘텐츠 생성 실패: ${error.response?.data?.detail || error.message}`)
                  } finally {
                    setGeneratingForTitle(null)
                  }
                }}
                disabled={generatingForTitle === selectedTitleForModal.title}
                className="flex-1 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
              >
                <Sparkles className="w-5 h-5" />
                {generatingForTitle === selectedTitleForModal.title ? '생성 중...' : '콘텐츠 생성'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
