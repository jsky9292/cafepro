import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { cafesApi, contentsApi, keywordsApi } from '@/services/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

export default function Analytics() {
  const [cafeId, setCafeId] = useState<number>(0)

  const { data: cafes } = useQuery({
    queryKey: ['cafes'],
    queryFn: () => cafesApi.list().then((res) => res.data),
  })

  const { data: contentStats } = useQuery({
    queryKey: ['content-stats', cafeId],
    queryFn: () => contentsApi.stats(cafeId).then((res) => res.data),
    enabled: cafeId > 0,
  })

  const { data: keywordStats } = useQuery({
    queryKey: ['keyword-stats', cafeId],
    queryFn: () => keywordsApi.stats(cafeId).then((res) => res.data),
    enabled: cafeId > 0,
  })

  // 자동으로 첫 번째 카페 선택
  if (cafes && cafes.length > 0 && cafeId === 0) {
    setCafeId(cafes[0].id)
  }

  // 차트 데이터 준비
  const statusData = contentStats
    ? Object.entries(contentStats.status_distribution).map(([name, value]) => ({
        name,
        value,
      }))
    : []

  const typeData = contentStats
    ? Object.entries(contentStats.type_distribution).map(([name, value]) => ({
        name,
        value,
      }))
    : []

  const keywordTypeData = keywordStats
    ? Object.entries(keywordStats.type_distribution).map(([name, value]) => ({
        name,
        value,
      }))
    : []

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6']

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">통계 분석</h1>
        <p className="text-gray-600 mt-2">콘텐츠 및 키워드 성과를 분석하세요</p>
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

      {contentStats && keywordStats ? (
        <>
          {/* 주요 지표 */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600 text-sm">총 콘텐츠</p>
              <p className="text-3xl font-bold text-blue-600">{contentStats.total_contents}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600 text-sm">평균 품질</p>
              <p className="text-3xl font-bold text-green-600">
                {contentStats.avg_quality_score.toFixed(1)}
              </p>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600 text-sm">총 조회수</p>
              <p className="text-3xl font-bold text-purple-600">{contentStats.total_views}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600 text-sm">총 키워드</p>
              <p className="text-3xl font-bold text-orange-600">{keywordStats.total_keywords}</p>
            </div>
          </div>

          {/* 차트 */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            {/* 콘텐츠 상태 분포 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">콘텐츠 상태 분포</h2>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={statusData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {statusData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* 콘텐츠 타입 분포 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">콘텐츠 타입 분포</h2>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={typeData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="value" fill="#3B82F6" name="개수" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* 키워드 타입 분포 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">키워드 타입 분포</h2>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={keywordTypeData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="value" fill="#10B981" name="개수" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* 키워드 통계 요약 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">키워드 통계</h2>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">총 키워드</span>
                  <span className="text-2xl font-bold text-blue-600">
                    {keywordStats.total_keywords}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">총 사용 횟수</span>
                  <span className="text-2xl font-bold text-green-600">
                    {keywordStats.total_used}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">평균 우선순위</span>
                  <span className="text-2xl font-bold text-purple-600">
                    {keywordStats.avg_priority.toFixed(1)}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">키워드당 평균 사용</span>
                  <span className="text-2xl font-bold text-orange-600">
                    {keywordStats.total_keywords > 0
                      ? (keywordStats.total_used / keywordStats.total_keywords).toFixed(1)
                      : 0}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
          <p>카페를 선택하면 통계가 표시됩니다</p>
        </div>
      )}
    </div>
  )
}
