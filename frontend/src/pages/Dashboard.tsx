import { useQuery } from '@tanstack/react-query'
import { cafesApi, contentsApi, keywordsApi, schedulesApi } from '@/services/api'
import { FileText, Hash, Calendar, TrendingUp, Home } from 'lucide-react'

export default function Dashboard() {
  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const activeCafe = cafes?.[0]

  const { data: contentStats } = useQuery({
    queryKey: ['content-stats', activeCafe?.id],
    queryFn: () => contentsApi.stats(activeCafe!.id).then((res) => res.data),
    enabled: !!activeCafe,
  })

  const { data: keywordStats } = useQuery({
    queryKey: ['keyword-stats', activeCafe?.id],
    queryFn: () => keywordsApi.stats(activeCafe!.id).then((res) => res.data),
    enabled: !!activeCafe,
  })

  const { data: scheduleStats } = useQuery({
    queryKey: ['schedule-stats', activeCafe?.id],
    queryFn: () => schedulesApi.stats(activeCafe!.id).then((res) => res.data),
    enabled: !!activeCafe,
  })

  const stats = [
    {
      name: '총 콘텐츠',
      value: contentStats?.total_contents || 0,
      icon: FileText,
      color: 'bg-blue-500',
    },
    {
      name: '평균 품질 점수',
      value: `${contentStats?.avg_quality_score || 0}점`,
      icon: TrendingUp,
      color: 'bg-green-500',
    },
    {
      name: '총 키워드',
      value: keywordStats?.total_keywords || 0,
      icon: Hash,
      color: 'bg-purple-500',
    },
    {
      name: '예정된 스케줄',
      value: scheduleStats?.upcoming_count || 0,
      icon: Calendar,
      color: 'bg-orange-500',
    },
  ]

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">대시보드</h1>
        <p className="text-gray-600 mt-2">카페 콘텐츠 관리 시스템 현황</p>
      </div>

      {/* 카페 선택 */}
      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-lg font-semibold mb-4">현재 카페</h2>
        {activeCafe ? (
          <div>
            <h3 className="text-xl font-bold text-blue-600">{activeCafe.name}</h3>
            <p className="text-gray-600 mt-1">{activeCafe.description}</p>
            <div className="flex gap-4 mt-4 text-sm">
              <span className="text-gray-500">회원: {activeCafe.total_members}명</span>
              <span className="text-gray-500">일방문자: {activeCafe.daily_visitors}명</span>
            </div>
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-gray-500 mb-4">등록된 카페가 없습니다</p>
            <a
              href="/cafes"
              className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              첫 카페 추가하기
            </a>
          </div>
        )}
      </div>

      {/* 통계 카드 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm">{stat.name}</p>
                  <p className="text-2xl font-bold mt-2">{stat.value}</p>
                </div>
                <div className={`${stat.color} p-3 rounded-lg`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* 콘텐츠 상태 분포 */}
      {contentStats && (
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4">콘텐츠 상태 분포</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(contentStats.status_distribution).map(([status, count]) => (
              <div key={status} className="text-center">
                <p className="text-3xl font-bold text-blue-600">{count}</p>
                <p className="text-gray-600 mt-1 capitalize">{status}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 빠른 작업 */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">빠른 작업</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <a
            href="/cafes"
            className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-green-500 hover:bg-green-50 transition-colors text-center"
          >
            <Home className="w-8 h-8 mx-auto mb-2 text-green-600" />
            <p className="font-medium">카페 관리</p>
          </a>
          <a
            href="/generate"
            className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors text-center"
          >
            <FileText className="w-8 h-8 mx-auto mb-2 text-blue-600" />
            <p className="font-medium">콘텐츠 생성</p>
          </a>
          <a
            href="/keywords"
            className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-colors text-center"
          >
            <Hash className="w-8 h-8 mx-auto mb-2 text-purple-600" />
            <p className="font-medium">키워드 추가</p>
          </a>
          <a
            href="/schedules"
            className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-orange-500 hover:bg-orange-50 transition-colors text-center"
          >
            <Calendar className="w-8 h-8 mx-auto mb-2 text-orange-600" />
            <p className="font-medium">스케줄 등록</p>
          </a>
        </div>
      </div>
    </div>
  )
}
