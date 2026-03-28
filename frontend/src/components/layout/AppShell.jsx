import { useEffect, useMemo, useState } from 'react'
import { BookOpen, Heart, Scroll, Sparkles } from 'lucide-react'
import RecommendationsPage from '../../pages/RecommendationsPage'
import HistoryPage from '../../pages/HistoryPage'
import FavoritesPage from '../../pages/FavoritesPage'
import ImportsPage from '../../pages/ImportsPage'
import { api } from '../../services/api'

const NAV_ITEMS = [
  { id: 'recommendations', label: '推荐金句', icon: Sparkles },
  { id: 'history', label: '实时记录', icon: Scroll },
  { id: 'favorites', label: '我的收藏', icon: Heart },
  { id: 'imports', label: '书名采集', icon: BookOpen },
]

export default function AppShell() {
  const [activePage, setActivePage] = useState('recommendations')
  const [sessionId, setSessionId] = useState(null)
  const [bootstrapped, setBootstrapped] = useState(false)
  const [quoteCount, setQuoteCount] = useState(0)
  const [favoriteCount, setFavoriteCount] = useState(0)

  useEffect(() => {
    let cancelled = false

    async function bootstrap() {
      const payload = await api.bootstrap()
      if (cancelled) return

      setQuoteCount(payload.quotes_count ?? 0)
      setFavoriteCount(payload.favorites_count ?? 0)

      if (payload.latest_session?.id) {
        setSessionId(payload.latest_session.id)
      } else {
        const created = await api.createSession('Live conversation')
        if (!cancelled) {
          setSessionId(created.id)
        }
      }

      if (!cancelled) {
        setBootstrapped(true)
      }
    }

    bootstrap().catch((error) => {
      console.error('bootstrap failed', error)
    })

    return () => {
      cancelled = true
    }
  }, [])

  const sharedProps = useMemo(
    () => ({
      sessionId,
      bootstrapped,
      onFavoriteCountChange: setFavoriteCount,
      onQuoteCountChange: setQuoteCount,
    }),
    [sessionId, bootstrapped]
  )

  return (
    <div className="app-shell">
      <aside className="side-nav">
        <div className="brand-block">
          <div className="brand-mark">CB</div>
          <div>
            <h1>ChatBuff Local</h1>
            <p>本地优先的语音分析与金句推荐助手</p>
          </div>
        </div>

        <nav className="nav-list">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const active = item.id === activePage
            return (
              <button
                key={item.id}
                className={`nav-item ${active ? 'is-active' : ''}`}
                onClick={() => setActivePage(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="stats-card">
          <div>
            <strong>{quoteCount}</strong>
            <span>本地金句</span>
          </div>
          <div>
            <strong>{favoriteCount}</strong>
            <span>我的收藏</span>
          </div>
        </div>
      </aside>

      <main className="page-stage">
        {activePage === 'recommendations' && <RecommendationsPage {...sharedProps} />}
        {activePage === 'history' && <HistoryPage {...sharedProps} />}
        {activePage === 'favorites' && <FavoritesPage {...sharedProps} />}
        {activePage === 'imports' && <ImportsPage {...sharedProps} />}
      </main>
    </div>
  )
}
