import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { Home, FileText, Calendar, BarChart, Hash, Folder, Coffee, Settings as SettingsIcon } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import CafeManager from './pages/CafeManager'
import ContentGenerator from './pages/ContentGenerator'
import ContentManager from './pages/ContentManager'
import KeywordManager from './pages/KeywordManager'
import ScheduleManager from './pages/ScheduleManager'
import Analytics from './pages/Analytics'
import Settings from './pages/Settings'

function App() {
  const location = useLocation()

  const navigation = [
    { name: '대시보드', path: '/', icon: Home },
    { name: '카페 관리', path: '/cafes', icon: Coffee },
    { name: '콘텐츠 생성', path: '/generate', icon: FileText },
    { name: '콘텐츠 관리', path: '/contents', icon: Folder },
    { name: '키워드 관리', path: '/keywords', icon: Hash },
    { name: '스케줄 관리', path: '/schedules', icon: Calendar },
    { name: '통계 분석', path: '/analytics', icon: BarChart },
    { name: '설정', path: '/settings', icon: SettingsIcon },
  ]

  return (
    <div className="flex h-screen bg-gray-100">
      {/* 사이드바 */}
      <div className="w-64 bg-white shadow-lg">
        <div className="flex items-center justify-center h-16 bg-blue-600 text-white">
          <h1 className="text-xl font-bold">CafePro</h1>
        </div>
        <nav className="mt-6">
          {navigation.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center px-6 py-3 text-gray-700 hover:bg-blue-50 hover:text-blue-600 transition-colors ${
                  isActive ? 'bg-blue-50 text-blue-600 border-r-4 border-blue-600' : ''
                }`}
              >
                <Icon className="w-5 h-5 mr-3" />
                <span className="font-medium">{item.name}</span>
              </Link>
            )
          })}
        </nav>
      </div>

      {/* 메인 컨텐츠 */}
      <div className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/cafes" element={<CafeManager />} />
          <Route path="/generate" element={<ContentGenerator />} />
          <Route path="/contents" element={<ContentManager />} />
          <Route path="/keywords" element={<KeywordManager />} />
          <Route path="/schedules" element={<ScheduleManager />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </div>
    </div>
  )
}

export default App
