import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { cafesApi, keywordsApi } from '@/services/api'
import { KeywordType } from '@/types'
import { Plus, Trash2, TrendingUp, Search, Sparkles } from 'lucide-react'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function KeywordManager() {
  const queryClient = useQueryClient()
  const [cafeId, setCafeId] = useState<number>(0)
  const [showAddForm, setShowAddForm] = useState(false)
  const [newKeyword, setNewKeyword] = useState({
    keyword: '',
    keyword_type: KeywordType.CORE,
    priority: 5,
    search_volume: 0,
    competition: 0.5,
  })
  const [analyzing, setAnalyzing] = useState(false)
  const [analysisResult, setAnalysisResult] = useState<any>(null)

  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const { data: keywords } = useQuery({
    queryKey: ['keywords', cafeId],
    queryFn: () => keywordsApi.list({ cafe_id: cafeId || undefined }).then((res) => res.data),
  })

  const { data: stats } = useQuery({
    queryKey: ['keyword-stats', cafeId],
    queryFn: () => keywordsApi.stats(cafeId).then((res) => res.data),
    enabled: cafeId > 0,
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => keywordsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['keywords'] })
      queryClient.invalidateQueries({ queryKey: ['keyword-stats'] })
      setShowAddForm(false)
      setNewKeyword({
        keyword: '',
        keyword_type: KeywordType.CORE,
        priority: 5,
        search_volume: 0,
        competition: 0.5,
      })
      setAnalysisResult(null)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => keywordsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['keywords'] })
      queryClient.invalidateQueries({ queryKey: ['keyword-stats'] })
    },
  })

  const handleAnalyze = async () => {
    if (!newKeyword.keyword.trim()) {
      alert('키워드를 입력해주세요')
      return
    }

    setAnalyzing(true)
    try {
      const response = await axios.post(`${API_BASE_URL}/keyword-analysis/analyze`, {
        keyword: newKeyword.keyword
      })

      const analysis = response.data
      setAnalysisResult(analysis)

      // 분석 결과를 바탕으로 자동 입력
      const searchVolume = analysis.blog_count + analysis.news_count

      // 키워드 타입 자동 추천
      let recommendedType = KeywordType.CORE
      if (analysis.popularity_score >= 80) {
        recommendedType = KeywordType.TRENDING
      } else if (searchVolume < 100) {
        recommendedType = KeywordType.LONGTAIL
      }

      // 우선순위 자동 계산 (인기도 점수 기반)
      const priority = Math.min(10, Math.max(1, Math.ceil(analysis.popularity_score / 10)))

      setNewKeyword({
        ...newKeyword,
        search_volume: searchVolume,
        keyword_type: recommendedType,
        priority: priority,
        competition: Math.min(1, searchVolume / 10000),
      })

      alert('✅ 키워드 분석 완료! 검색량과 우선순위가 자동으로 설정되었습니다.')
    } catch (error: any) {
      console.error('키워드 분석 실패:', error)
      alert(`키워드 분석 실패: ${error.response?.data?.detail || error.message}`)
    } finally {
      setAnalyzing(false)
    }
  }

  const handleAdd = () => {
    if (!newKeyword.keyword || cafeId === 0) {
      alert('키워드와 카페를 선택해주세요')
      return
    }

    createMutation.mutate({
      ...newKeyword,
      cafe_id: cafeId,
    })
  }

  // 자동으로 첫 번째 카페 선택
  if (cafes && cafes.length > 0 && cafeId === 0) {
    setCafeId(cafes[0].id)
  }

  const typeLabels = {
    [KeywordType.CORE]: '핵심',
    [KeywordType.LONGTAIL]: '롱테일',
    [KeywordType.SEASONAL]: '계절성',
    [KeywordType.TRENDING]: '트렌드',
  }

  const typeColors = {
    [KeywordType.CORE]: 'bg-blue-100 text-blue-800',
    [KeywordType.LONGTAIL]: 'bg-green-100 text-green-800',
    [KeywordType.SEASONAL]: 'bg-purple-100 text-purple-800',
    [KeywordType.TRENDING]: 'bg-red-100 text-red-800',
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">키워드 관리</h1>
            <p className="text-gray-600 mt-2">콘텐츠 생성에 사용할 키워드를 관리하세요</p>
          </div>
          <button
            onClick={() => setShowAddForm(!showAddForm)}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            키워드 추가
          </button>
        </div>
      </div>

      {/* 통계 */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-sm text-gray-600">총 키워드</p>
            <p className="text-2xl font-bold text-blue-600">{stats.total_keywords}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-sm text-gray-600">총 사용 횟수</p>
            <p className="text-2xl font-bold text-green-600">{stats.total_used}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-sm text-gray-600">평균 우선순위</p>
            <p className="text-2xl font-bold text-purple-600">{stats.avg_priority.toFixed(1)}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-sm text-gray-600">타입 분포</p>
            <div className="text-xs text-gray-600 mt-1">
              {Object.entries(stats.type_distribution).map(([type, count]) => (
                <div key={type}>
                  {typeLabels[type as KeywordType]}: {count}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 카페 선택 */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">카페</label>
        <select
          value={cafeId}
          onChange={(e) => setCafeId(Number(e.target.value))}
          className="w-full md:w-1/2 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value={0}>카페 선택</option>
          {cafes?.map((cafe) => (
            <option key={cafe.id} value={cafe.id}>
              {cafe.name}
            </option>
          ))}
        </select>
      </div>

      {/* 추가 폼 */}
      {showAddForm && (
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">새 키워드 추가</h2>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">키워드</label>
            <div className="flex gap-2">
              <input
                type="text"
                value={newKeyword.keyword}
                onChange={(e) => setNewKeyword({ ...newKeyword, keyword: e.target.value })}
                placeholder="예: 에어컨 설치"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <button
                onClick={handleAnalyze}
                disabled={analyzing || !newKeyword.keyword.trim()}
                className="flex items-center gap-2 px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                <Search className="w-4 h-4" />
                {analyzing ? '분석 중...' : 'AI 분석'}
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              네이버 검색 API로 키워드를 분석하여 검색량, 타입, 우선순위를 자동 설정합니다
            </p>
          </div>

          {/* 분석 결과 */}
          {analysisResult && (
            <div className="mb-4 p-4 bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg">
              <div className="flex items-center gap-2 mb-3">
                <Sparkles className="w-5 h-5 text-green-600" />
                <h3 className="font-semibold text-gray-800">분석 결과</h3>
              </div>

              <div className="grid grid-cols-3 gap-3 mb-3">
                <div className="p-2 bg-white rounded text-center">
                  <div className="text-xs text-gray-600">인기도</div>
                  <div className="text-lg font-bold text-green-600">{analysisResult.popularity_score}점</div>
                </div>
                <div className="p-2 bg-white rounded text-center">
                  <div className="text-xs text-gray-600">블로그</div>
                  <div className="text-lg font-bold text-blue-600">{analysisResult.blog_count?.toLocaleString()}</div>
                </div>
                <div className="p-2 bg-white rounded text-center">
                  <div className="text-xs text-gray-600">뉴스</div>
                  <div className="text-lg font-bold text-purple-600">{analysisResult.news_count?.toLocaleString()}</div>
                </div>
              </div>

              {analysisResult.content_suggestions && analysisResult.content_suggestions.length > 0 && (
                <div className="p-3 bg-white rounded-lg">
                  <div className="text-xs font-medium text-gray-700 mb-2">💡 추천 콘텐츠 타입</div>
                  <div className="space-y-1">
                    {analysisResult.content_suggestions.slice(0, 3).map((suggestion: string, idx: number) => (
                      <div key={idx} className="text-xs text-gray-600">• {suggestion}</div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                타입 {analysisResult && <span className="text-green-600 text-xs">(AI 추천)</span>}
              </label>
              <select
                value={newKeyword.keyword_type}
                onChange={(e) =>
                  setNewKeyword({ ...newKeyword, keyword_type: e.target.value as KeywordType })
                }
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {Object.entries(typeLabels).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                우선순위 (1-10) {analysisResult && <span className="text-green-600 text-xs">(AI 추천)</span>}
              </label>
              <input
                type="number"
                min="1"
                max="10"
                value={newKeyword.priority}
                onChange={(e) =>
                  setNewKeyword({ ...newKeyword, priority: Number(e.target.value) })
                }
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                검색량 {analysisResult && <span className="text-green-600 text-xs">(API 자동)</span>}
              </label>
              <input
                type="number"
                min="0"
                value={newKeyword.search_volume}
                onChange={(e) =>
                  setNewKeyword({ ...newKeyword, search_volume: Number(e.target.value) })
                }
                readOnly={!!analysisResult}
                className={`w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${analysisResult ? 'bg-gray-50' : ''}`}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                경쟁도 (0-1) {analysisResult && <span className="text-green-600 text-xs">(AI 추천)</span>}
              </label>
              <input
                type="number"
                min="0"
                max="1"
                step="0.1"
                value={newKeyword.competition}
                onChange={(e) =>
                  setNewKeyword({ ...newKeyword, competition: Number(e.target.value) })
                }
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>

          <div className="flex gap-2 mt-4">
            <button
              onClick={handleAdd}
              disabled={createMutation.isPending}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              {createMutation.isPending ? '추가 중...' : '추가'}
            </button>
            <button
              onClick={() => setShowAddForm(false)}
              className="bg-gray-200 text-gray-700 px-6 py-2 rounded-lg hover:bg-gray-300"
            >
              취소
            </button>
          </div>
        </div>
      )}

      {/* 키워드 목록 */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
          <p className="text-sm text-gray-600">
            💡 <strong>팁:</strong> 키워드를 추가할 때 "AI 분석" 버튼을 클릭하면 네이버 API로 실시간 검색량과 트렌드를 자동 분석합니다!
          </p>
        </div>
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                키워드
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                타입
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                우선순위
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                사용 횟수
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                검색량
              </th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                작업
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {keywords && keywords.length > 0 ? (
              keywords.map((keyword) => (
                <tr key={keyword.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">
                    {keyword.keyword}
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        typeColors[keyword.keyword_type]
                      }`}
                    >
                      {typeLabels[keyword.keyword_type]}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">
                    <div className="flex items-center">
                      <TrendingUp className="w-4 h-4 mr-1 text-blue-500" />
                      {keyword.priority}
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">{keyword.used_count}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{keyword.search_volume}</td>
                  <td className="px-6 py-4 text-right text-sm font-medium">
                    <button
                      onClick={() => {
                        if (confirm('정말 삭제하시겠습니까?')) {
                          deleteMutation.mutate(keyword.id)
                        }
                      }}
                      className="text-red-600 hover:text-red-900"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={6} className="px-6 py-4 text-center text-gray-500">
                  키워드가 없습니다
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
