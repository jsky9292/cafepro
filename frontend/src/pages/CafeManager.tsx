import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { cafesApi } from '@/services/api'
import { Plus, Edit, Trash2, Users, Eye } from 'lucide-react'

export default function CafeManager() {
  const queryClient = useQueryClient()
  const [showAddForm, setShowAddForm] = useState(false)
  const [editingCafe, setEditingCafe] = useState<any>(null)
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    url: '',
    category: '',
    total_members: 0,
    daily_visitors: 0,
  })

  // URL 정규화 함수 - 프로토콜을 제거하고 https://를 추가
  const normalizeUrl = (url: string): string => {
    if (!url) return ''

    // 모든 프로토콜 제거 (http://, https://, htttps://, etc.)
    let cleanUrl = url.replace(/^[a-zA-Z]+:\/\//, '')

    // 앞뒤 공백 제거
    cleanUrl = cleanUrl.trim()

    // https:// 추가
    return `https://${cleanUrl}`
  }

  const { data: cafes, isLoading } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => {
      console.log('카페 생성 시도:', data)
      return cafesApi.create(data)
    },
    onSuccess: () => {
      console.log('카페 생성 성공!')
      queryClient.invalidateQueries({ queryKey: ['cafes'] })
      setShowAddForm(false)
      resetForm()
      alert('카페가 성공적으로 추가되었습니다!')
    },
    onError: (error: any) => {
      console.error('카페 생성 실패:', error)
      alert(`카페 추가 실패: ${error.message || '서버 오류'}`)
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: any }) => {
      console.log('카페 수정 시도:', id, data)
      return cafesApi.update(id, data)
    },
    onSuccess: () => {
      console.log('카페 수정 성공!')
      queryClient.invalidateQueries({ queryKey: ['cafes'] })
      setEditingCafe(null)
      resetForm()
      alert('카페가 성공적으로 수정되었습니다!')
    },
    onError: (error: any) => {
      console.error('카페 수정 실패:', error)
      alert(`카페 수정 실패: ${error.message || '서버 오류'}`)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => {
      console.log('카페 삭제 시도:', id)
      return cafesApi.delete(id)
    },
    onSuccess: () => {
      console.log('카페 삭제 성공!')
      queryClient.invalidateQueries({ queryKey: ['cafes'] })
      alert('카페가 성공적으로 삭제되었습니다!')
    },
    onError: (error: any) => {
      console.error('카페 삭제 실패:', error)
      alert(`카페 삭제 실패: ${error.message || '서버 오류'}`)
    },
  })

  const resetForm = () => {
    setFormData({
      name: '',
      description: '',
      url: '',
      category: '',
      total_members: 0,
      daily_visitors: 0,
    })
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    console.log('폼 제출:', formData)

    // 필수 항목 검증
    if (!formData.name.trim()) {
      alert('카페명을 입력해주세요.')
      return
    }

    if (editingCafe) {
      console.log('카페 수정 모드')
      updateMutation.mutate({ id: editingCafe.id, data: formData })
    } else {
      console.log('카페 생성 모드')
      createMutation.mutate(formData)
    }
  }

  const handleEdit = (cafe: any) => {
    setEditingCafe(cafe)
    setFormData({
      name: cafe.name,
      description: cafe.description || '',
      url: cafe.url || '',
      category: cafe.category || '',
      total_members: cafe.total_members,
      daily_visitors: cafe.daily_visitors,
    })
    setShowAddForm(true)
  }

  const handleCancel = () => {
    setShowAddForm(false)
    setEditingCafe(null)
    resetForm()
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">카페 관리</h1>
            <p className="text-gray-600 mt-2">네이버 카페를 추가하고 관리하세요</p>
          </div>
          {!showAddForm && (
            <button
              onClick={() => {
                console.log('카페 추가 버튼 클릭')
                setShowAddForm(true)
              }}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2 cursor-pointer"
              type="button"
            >
              <Plus className="w-5 h-5" />
              카페 추가
            </button>
          )}
        </div>
      </div>

      {/* 추가/수정 폼 */}
      {showAddForm && (
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">
            {editingCafe ? '카페 수정' : '새 카페 추가'}
          </h2>
          <form onSubmit={handleSubmit}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  카페명 <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="예: 냉난방프로"
                  required
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">설명</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="카페에 대한 설명을 입력하세요"
                  rows={3}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">카페 URL</label>
                <input
                  type="url"
                  value={formData.url}
                  onChange={(e) => setFormData({ ...formData, url: e.target.value })}
                  placeholder="https://cafe.naver.com/yourcare"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">카테고리</label>
                <select
                  value={formData.category}
                  onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">선택하세요</option>
                  <option value="hvac">냉난방</option>
                  <option value="trade">무역/유통</option>
                  <option value="other">기타</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">회원 수</label>
                <input
                  type="number"
                  value={formData.total_members || ''}
                  onChange={(e) =>
                    setFormData({ ...formData, total_members: Number(e.target.value) || 0 })
                  }
                  placeholder="0"
                  min="0"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">일방문자</label>
                <input
                  type="number"
                  value={formData.daily_visitors || ''}
                  onChange={(e) =>
                    setFormData({ ...formData, daily_visitors: Number(e.target.value) || 0 })
                  }
                  placeholder="0"
                  min="0"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            <div className="flex gap-2 mt-6">
              <button
                type="submit"
                disabled={createMutation.isPending || updateMutation.isPending}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
              >
                {createMutation.isPending || updateMutation.isPending
                  ? '처리 중...'
                  : editingCafe
                  ? '수정'
                  : '추가'}
              </button>
              <button
                type="button"
                onClick={handleCancel}
                className="bg-gray-200 text-gray-700 px-6 py-2 rounded-lg hover:bg-gray-300"
              >
                취소
              </button>
            </div>
          </form>
        </div>
      )}

      {/* 카페 목록 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {isLoading ? (
          <div className="col-span-full text-center py-12 text-gray-500">로딩 중...</div>
        ) : cafes && cafes.length > 0 ? (
          cafes.map((cafe) => (
            <div key={cafe.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow">
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h3 className="text-xl font-bold text-gray-800 mb-2">{cafe.name}</h3>
                    {cafe.category && (
                      <span className="inline-block px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded">
                        {cafe.category === 'hvac'
                          ? '냉난방'
                          : cafe.category === 'trade'
                          ? '무역/유통'
                          : '기타'}
                      </span>
                    )}
                  </div>
                  <span
                    className={`px-2 py-1 text-xs rounded ${
                      cafe.is_active
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {cafe.is_active ? '활성' : '비활성'}
                  </span>
                </div>

                {cafe.description && (
                  <p className="text-gray-600 text-sm mb-4 line-clamp-2">{cafe.description}</p>
                )}

                {cafe.url && (
                  <a
                    href={normalizeUrl(cafe.url)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-600 text-sm hover:underline mb-4 flex items-center gap-1"
                  >
                    <Eye className="w-4 h-4" />
                    카페 방문
                  </a>
                )}

                <div className="flex items-center gap-4 text-sm text-gray-600 mb-4">
                  <div className="flex items-center gap-1">
                    <Users className="w-4 h-4" />
                    <span>회원 {cafe.total_members.toLocaleString()}명</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Eye className="w-4 h-4" />
                    <span>일방문 {cafe.daily_visitors.toLocaleString()}명</span>
                  </div>
                </div>

                <div className="flex gap-2 pt-4 border-t">
                  <button
                    onClick={() => handleEdit(cafe)}
                    className="flex-1 flex items-center justify-center gap-2 px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                  >
                    <Edit className="w-4 h-4" />
                    수정
                  </button>
                  <button
                    onClick={() => {
                      if (confirm('정말 삭제하시겠습니까?')) {
                        deleteMutation.mutate(cafe.id)
                      }
                    }}
                    className="flex-1 flex items-center justify-center gap-2 px-4 py-2 text-sm bg-red-50 text-red-600 hover:bg-red-100 rounded-lg transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                    삭제
                  </button>
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="col-span-full text-center py-12">
            <p className="text-gray-500 mb-4">등록된 카페가 없습니다</p>
            <button
              onClick={() => setShowAddForm(true)}
              className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="w-5 h-5" />
              첫 카페 추가하기
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
