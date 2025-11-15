import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { cafesApi, schedulesApi, contentsApi } from '@/services/api'
import { ScheduleStatus, ContentStatus } from '@/types'
import { Calendar, Trash2, Plus } from 'lucide-react'
import { format } from 'date-fns'

export default function ScheduleManager() {
  const queryClient = useQueryClient()
  const [cafeId, setCafeId] = useState<number>(0)
  const [showAddForm, setShowAddForm] = useState(false)
  const [newSchedule, setNewSchedule] = useState({
    content_id: 0,
    scheduled_time: '',
  })

  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const { data: schedules } = useQuery({
    queryKey: ['schedules', cafeId],
    queryFn: () => schedulesApi.list({ cafe_id: cafeId || undefined }).then((res) => res.data),
  })

  const { data: readyContents } = useQuery({
    queryKey: ['ready-contents', cafeId],
    queryFn: () =>
      contentsApi.list({ cafe_id: cafeId, status: ContentStatus.READY }).then((res) => res.data),
    enabled: cafeId > 0,
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => schedulesApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['schedules'] })
      setShowAddForm(false)
      setNewSchedule({ content_id: 0, scheduled_time: '' })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => schedulesApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['schedules'] })
    },
  })

  const handleAdd = () => {
    if (!newSchedule.content_id || !newSchedule.scheduled_time || cafeId === 0) {
      alert('모든 필드를 입력해주세요')
      return
    }

    createMutation.mutate({
      cafe_id: cafeId,
      content_id: newSchedule.content_id,
      scheduled_time: new Date(newSchedule.scheduled_time).toISOString(),
      is_manual: true,
    })
  }

  // 자동으로 첫 번째 카페 선택
  if (cafes && cafes.length > 0 && cafeId === 0) {
    setCafeId(cafes[0].id)
  }

  const statusLabels = {
    [ScheduleStatus.PENDING]: '대기',
    [ScheduleStatus.READY]: '준비',
    [ScheduleStatus.COMPLETED]: '완료',
    [ScheduleStatus.FAILED]: '실패',
    [ScheduleStatus.CANCELLED]: '취소',
  }

  const statusColors = {
    [ScheduleStatus.PENDING]: 'bg-yellow-100 text-yellow-800',
    [ScheduleStatus.READY]: 'bg-green-100 text-green-800',
    [ScheduleStatus.COMPLETED]: 'bg-blue-100 text-blue-800',
    [ScheduleStatus.FAILED]: 'bg-red-100 text-red-800',
    [ScheduleStatus.CANCELLED]: 'bg-gray-100 text-gray-800',
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">스케줄 관리</h1>
            <p className="text-gray-600 mt-2">콘텐츠 발행 스케줄을 관리하세요</p>
          </div>
          <button
            onClick={() => setShowAddForm(!showAddForm)}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            스케줄 추가
          </button>
        </div>
      </div>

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
          <h2 className="text-lg font-semibold mb-4">새 스케줄 추가</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">콘텐츠</label>
              <select
                value={newSchedule.content_id}
                onChange={(e) =>
                  setNewSchedule({ ...newSchedule, content_id: Number(e.target.value) })
                }
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value={0}>콘텐츠 선택</option>
                {readyContents?.map((content) => (
                  <option key={content.id} value={content.id}>
                    {content.title}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">발행 일시</label>
              <input
                type="datetime-local"
                value={newSchedule.scheduled_time}
                onChange={(e) =>
                  setNewSchedule({ ...newSchedule, scheduled_time: e.target.value })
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

      {/* 스케줄 목록 */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                예정 시간
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                콘텐츠 ID
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                상태
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                타입
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                실행 시간
              </th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                작업
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {schedules && schedules.length > 0 ? (
              schedules.map((schedule) => (
                <tr key={schedule.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900">
                    <div className="flex items-center">
                      <Calendar className="w-4 h-4 mr-2 text-gray-400" />
                      {format(new Date(schedule.scheduled_time), 'yyyy-MM-dd HH:mm')}
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">
                    {schedule.content_id || '-'}
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        statusColors[schedule.status]
                      }`}
                    >
                      {statusLabels[schedule.status]}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">
                    {schedule.is_manual ? '수동' : '자동'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {schedule.executed_at
                      ? format(new Date(schedule.executed_at), 'yyyy-MM-dd HH:mm')
                      : '-'}
                  </td>
                  <td className="px-6 py-4 text-right text-sm font-medium">
                    <button
                      onClick={() => {
                        if (confirm('정말 삭제하시겠습니까?')) {
                          deleteMutation.mutate(schedule.id)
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
                  스케줄이 없습니다
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
