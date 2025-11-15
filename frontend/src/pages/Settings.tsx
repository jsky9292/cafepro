import { useState, useEffect } from 'react'
import { Save, Key, CheckCircle, AlertCircle } from 'lucide-react'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function Settings() {
  const [geminiApiKey, setGeminiApiKey] = useState('')
  const [naverClientId, setNaverClientId] = useState('')
  const [naverClientSecret, setNaverClientSecret] = useState('')
  const [geminiSaved, setGeminiSaved] = useState(false)
  const [naverSaved, setNaverSaved] = useState(false)
  const [geminiLoading, setGeminiLoading] = useState(false)
  const [naverLoading, setNaverLoading] = useState(false)
  const [keyStatus, setKeyStatus] = useState<any>(null)

  useEffect(() => {
    // API 키 상태 확인
    checkKeyStatus()
  }, [])

  const checkKeyStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/settings/api-key/status`)
      setKeyStatus(response.data)
    } catch (error) {
      console.error('상태 확인 실패:', error)
    }
  }

  const handleGeminiSave = async () => {
    if (!geminiApiKey.trim()) {
      alert('Gemini API 키를 입력해주세요')
      return
    }

    if (!geminiApiKey.startsWith('AIza')) {
      alert('올바른 Gemini API 키 형식이 아닙니다 (AIza로 시작해야 함)')
      return
    }

    setGeminiLoading(true)
    try {
      const response = await axios.post(`${API_BASE_URL}/settings/api-key/gemini`, {
        gemini_api_key: geminiApiKey
      })

      if (response.data.success) {
        setGeminiSaved(true)
        setTimeout(() => setGeminiSaved(false), 3000)
        alert('Gemini API 키가 저장되었습니다! 콘텐츠 생성을 시작할 수 있습니다.')
        checkKeyStatus()
        setGeminiApiKey('')
      }
    } catch (error: any) {
      console.error('저장 실패:', error)
      alert(`API 키 저장 실패: ${error.response?.data?.detail || error.message}`)
    } finally {
      setGeminiLoading(false)
    }
  }

  const handleNaverSave = async () => {
    if (!naverClientId.trim() || !naverClientSecret.trim()) {
      alert('네이버 Client ID와 Client Secret을 모두 입력해주세요')
      return
    }

    setNaverLoading(true)
    try {
      const response = await axios.post(`${API_BASE_URL}/settings/api-key/naver`, {
        naver_client_id: naverClientId,
        naver_client_secret: naverClientSecret
      })

      if (response.data.success) {
        setNaverSaved(true)
        setTimeout(() => setNaverSaved(false), 3000)
        alert('네이버 API 키가 저장되었습니다! 키워드 분석을 시작할 수 있습니다.')
        checkKeyStatus()
        setNaverClientId('')
        setNaverClientSecret('')
      }
    } catch (error: any) {
      console.error('저장 실패:', error)
      alert(`API 키 저장 실패: ${error.response?.data?.detail || error.message}`)
    } finally {
      setNaverLoading(false)
    }
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">설정</h1>
        <p className="text-gray-600 mt-2">API 키를 설정하여 CafePro의 모든 기능을 활용하세요</p>
      </div>

      <div className="max-w-2xl">
        {/* API 키 상태 표시 */}
        {keyStatus && (
          <div className="mb-6 space-y-3">
            {/* Gemini 상태 */}
            <div className={`p-4 rounded-lg border ${keyStatus.gemini?.configured ? 'bg-green-50 border-green-200' : 'bg-yellow-50 border-yellow-200'}`}>
              <div className="flex items-center gap-3">
                {keyStatus.gemini?.configured ? (
                  <>
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <div>
                      <p className="font-semibold text-green-900">Gemini API 연결됨</p>
                      <p className="text-sm text-green-700">모델: {keyStatus.gemini.model}</p>
                      {keyStatus.gemini.key_preview && (
                        <p className="text-xs text-green-600 mt-1">키: {keyStatus.gemini.key_preview}</p>
                      )}
                    </div>
                  </>
                ) : (
                  <>
                    <AlertCircle className="w-5 h-5 text-yellow-600" />
                    <div>
                      <p className="font-semibold text-yellow-900">Gemini API 미설정</p>
                      <p className="text-sm text-yellow-700">콘텐츠 생성을 위해 API 키를 입력해주세요</p>
                    </div>
                  </>
                )}
              </div>
            </div>

            {/* Naver 상태 */}
            <div className={`p-4 rounded-lg border ${keyStatus.naver?.configured ? 'bg-green-50 border-green-200' : 'bg-yellow-50 border-yellow-200'}`}>
              <div className="flex items-center gap-3">
                {keyStatus.naver?.configured ? (
                  <>
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <div>
                      <p className="font-semibold text-green-900">네이버 검색 API 연결됨</p>
                      {keyStatus.naver.client_id_preview && (
                        <p className="text-xs text-green-600 mt-1">Client ID: {keyStatus.naver.client_id_preview}</p>
                      )}
                    </div>
                  </>
                ) : (
                  <>
                    <AlertCircle className="w-5 h-5 text-yellow-600" />
                    <div>
                      <p className="font-semibold text-yellow-900">네이버 검색 API 미설정</p>
                      <p className="text-sm text-yellow-700">키워드 분석을 위해 API 키를 입력해주세요</p>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Gemini API 키 설정 */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex items-center gap-3 mb-4">
            <Key className="w-6 h-6 text-blue-600" />
            <h2 className="text-xl font-semibold text-gray-800">Gemini API 키</h2>
          </div>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API 키
            </label>
            <input
              type="password"
              value={geminiApiKey}
              onChange={(e) => setGeminiApiKey(e.target.value)}
              placeholder="AIza..."
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <p className="text-xs text-gray-500 mt-2">
              Gemini API 키는{' '}
              <a
                href="https://aistudio.google.com/app/apikey"
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline"
              >
                Google AI Studio
              </a>
              에서 발급받을 수 있습니다.
            </p>
          </div>

          <button
            onClick={handleGeminiSave}
            disabled={geminiLoading}
            className="flex items-center gap-2 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {geminiSaved ? (
              <>
                <CheckCircle className="w-5 h-5" />
                저장 완료
              </>
            ) : (
              <>
                <Save className="w-5 h-5" />
                {geminiLoading ? '저장 중...' : 'Gemini API 키 저장'}
              </>
            )}
          </button>
        </div>

        {/* Naver API 키 설정 */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex items-center gap-3 mb-4">
            <Key className="w-6 h-6 text-green-600" />
            <h2 className="text-xl font-semibold text-gray-800">네이버 검색 API</h2>
          </div>

          <div className="space-y-4 mb-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Client ID
              </label>
              <input
                type="text"
                value={naverClientId}
                onChange={(e) => setNaverClientId(e.target.value)}
                placeholder="네이버 Client ID를 입력하세요"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Client Secret
              </label>
              <input
                type="password"
                value={naverClientSecret}
                onChange={(e) => setNaverClientSecret(e.target.value)}
                placeholder="네이버 Client Secret을 입력하세요"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
            </div>

            <p className="text-xs text-gray-500">
              네이버 검색 API 키는{' '}
              <a
                href="https://developers.naver.com/apps/#/register"
                target="_blank"
                rel="noopener noreferrer"
                className="text-green-600 hover:underline"
              >
                네이버 개발자 센터
              </a>
              에서 발급받을 수 있습니다.
            </p>
          </div>

          <button
            onClick={handleNaverSave}
            disabled={naverLoading}
            className="flex items-center gap-2 bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {naverSaved ? (
              <>
                <CheckCircle className="w-5 h-5" />
                저장 완료
              </>
            ) : (
              <>
                <Save className="w-5 h-5" />
                {naverLoading ? '저장 중...' : '네이버 API 키 저장'}
              </>
            )}
          </button>
        </div>

        {/* API 정보 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-blue-900 mb-3">
              📌 Gemini 2.5 Flash
            </h3>
            <ul className="space-y-2 text-sm text-blue-800">
              <li>✅ 빠른 응답 속도</li>
              <li>✅ 하루 60회 무료 사용</li>
              <li>✅ 고품질 한국어 콘텐츠</li>
              <li>✅ 비용 효율적</li>
            </ul>
          </div>

          <div className="bg-green-50 border border-green-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-green-900 mb-3">
              🔍 네이버 검색 API
            </h3>
            <ul className="space-y-2 text-sm text-green-800">
              <li>✅ 실시간 키워드 분석</li>
              <li>✅ 블로그/뉴스 트렌드</li>
              <li>✅ 인기도 점수 측정</li>
              <li>✅ 콘텐츠 추천 제공</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
