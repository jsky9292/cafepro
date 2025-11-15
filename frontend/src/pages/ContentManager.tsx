import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { cafesApi, contentsApi } from '@/services/api'
import { ContentStatus } from '@/types'
import { Eye, Edit, Trash2, ExternalLink } from 'lucide-react'
import { format } from 'date-fns'

export default function ContentManager() {
  const queryClient = useQueryClient()
  const [cafeId, setCafeId] = useState<number>(0)
  const [statusFilter, setStatusFilter] = useState<ContentStatus | ''>('')
  const [selectedContent, setSelectedContent] = useState<any>(null)

  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const { data: contents, isLoading } = useQuery({
    queryKey: ['contents', cafeId, statusFilter],
    queryFn: () =>
      contentsApi
        .list({ cafe_id: cafeId || undefined, status: statusFilter || undefined })
        .then((res) => res.data),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => contentsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['contents'] })
    },
  })

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: ContentStatus }) =>
      contentsApi.update(id, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['contents'] })
      setSelectedContent(null)
    },
  })

  // 자동으로 첫 번째 카페 선택
  if (cafes && cafes.length > 0 && cafeId === 0) {
    setCafeId(cafes[0].id)
  }

  const statusLabels = {
    [ContentStatus.DRAFT]: '초안',
    [ContentStatus.READY]: '준비',
    [ContentStatus.PUBLISHED]: '발행됨',
    [ContentStatus.ARCHIVED]: '보관',
  }

  const statusColors = {
    [ContentStatus.DRAFT]: 'bg-gray-100 text-gray-800',
    [ContentStatus.READY]: 'bg-green-100 text-green-800',
    [ContentStatus.PUBLISHED]: 'bg-blue-100 text-blue-800',
    [ContentStatus.ARCHIVED]: 'bg-orange-100 text-orange-800',
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">콘텐츠 관리</h1>
        <p className="text-gray-600 mt-2">생성된 콘텐츠를 관리하고 수정하세요</p>
      </div>

      {/* 필터 */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">카페</label>
            <select
              value={cafeId}
              onChange={(e) => setCafeId(Number(e.target.value))}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value={0}>전체 카페</option>
              {cafes?.map((cafe) => (
                <option key={cafe.id} value={cafe.id}>
                  {cafe.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">상태</label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as ContentStatus | '')}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">전체 상태</option>
              {Object.entries(statusLabels).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* 콘텐츠 목록 */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                제목
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                상태
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                품질 점수
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                조회수
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                생성일
              </th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                작업
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {isLoading ? (
              <tr>
                <td colSpan={6} className="px-6 py-4 text-center text-gray-500">
                  로딩 중...
                </td>
              </tr>
            ) : contents && contents.length > 0 ? (
              contents.map((content) => (
                <tr key={content.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div className="text-sm font-medium text-gray-900">{content.title}</div>
                    <div className="text-sm text-gray-500">
                      {content.character_count}자 | {content.content_type}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        statusColors[content.status]
                      }`}
                    >
                      {statusLabels[content.status]}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">
                    <div className="flex items-center">
                      <span className="font-medium">{content.quality_score.toFixed(1)}</span>
                      <span className="text-gray-500 ml-1">/ 100</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">{content.views}</td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {format(new Date(content.created_at), 'yyyy-MM-dd HH:mm')}
                  </td>
                  <td className="px-6 py-4 text-right text-sm font-medium">
                    <button
                      onClick={() => setSelectedContent(content)}
                      className="text-blue-600 hover:text-blue-900 mr-3"
                    >
                      <Eye className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => {
                        if (confirm('정말 삭제하시겠습니까?')) {
                          deleteMutation.mutate(content.id)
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
                  콘텐츠가 없습니다
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* 상세 모달 */}
      {selectedContent && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-start justify-between mb-4">
                <h2 className="text-2xl font-bold text-gray-800">{selectedContent.title}</h2>
                <button
                  onClick={() => setSelectedContent(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>

              <div className="mb-6 flex gap-2">
                {Object.values(ContentStatus).map((status) => (
                  <button
                    key={status}
                    onClick={() =>
                      updateStatusMutation.mutate({ id: selectedContent.id, status })
                    }
                    className={`px-3 py-1 rounded-full text-sm font-medium ${
                      selectedContent.status === status
                        ? statusColors[status]
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    {statusLabels[status]}
                  </button>
                ))}
              </div>

              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div>
                    <span className="text-gray-600">품질 점수:</span>
                    <span className="ml-2 font-medium">
                      {selectedContent.quality_score.toFixed(1)}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">글자수:</span>
                    <span className="ml-2 font-medium">{selectedContent.character_count}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">키워드 밀도:</span>
                    <span className="ml-2 font-medium">
                      {selectedContent.keyword_density.toFixed(2)}%
                    </span>
                  </div>
                </div>

                <div className="border-t pt-4">
                  <h3 className="font-semibold mb-2">본문</h3>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <pre className="whitespace-pre-wrap text-sm text-gray-800">
                      {selectedContent.content}
                    </pre>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
