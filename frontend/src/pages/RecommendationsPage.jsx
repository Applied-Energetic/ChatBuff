import { useEffect, useState } from 'react'
import RecorderControls from '../components/audio/RecorderControls'
import QuoteCard from '../components/recommendations/QuoteCard'
import TranscriptPreview from '../components/recommendations/TranscriptPreview'
import { api } from '../services/api'

export default function RecommendationsPage({ sessionId, bootstrapped, onFavoriteCountChange }) {
  const [snapshot, setSnapshot] = useState(null)
  const [chunks, setChunks] = useState([])
  const [loading, setLoading] = useState(true)

  async function refreshSession() {
    if (!sessionId) return
    const detail = await api.getSession(sessionId)
    setChunks(detail.recent_chunks || [])
    setSnapshot(detail.latest_snapshot || null)
    setLoading(false)
  }

  useEffect(() => {
    if (!bootstrapped || !sessionId) return
    refreshSession().catch((error) => console.error(error))

    const timer = window.setInterval(() => {
      api
        .analyze(sessionId)
        .then((nextSnapshot) => {
          setSnapshot(nextSnapshot)
          return api.getSession(sessionId)
        })
        .then((detail) => setChunks(detail.recent_chunks || []))
        .catch((error) => console.error('analysis refresh failed', error))
    }, 10000)

    return () => window.clearInterval(timer)
  }, [bootstrapped, sessionId])

  async function handleTranscript(payload) {
    if (!sessionId) return
    await api.addChunk(sessionId, payload)
    const nextSnapshot = await api.analyze(sessionId)
    setSnapshot(nextSnapshot)
    await refreshSession()
  }

  async function handleFavorite(quoteId) {
    await api.addFavorite({ quote_id: quoteId, session_id: sessionId, note: '' })
    const favorites = await api.listFavorites()
    onFavoriteCountChange(favorites.items.length)
  }

  return (
    <div className="page-grid recommendations-layout">
      <div className="page-copy">
        <p className="eyebrow">Live view</p>
        <h1>推荐页保持在最前面，转写和摘要都为它服务。</h1>
        <p className="support-copy">
          系统每 10 秒根据最近五分钟的内容重新总结并刷新金句推荐。你只需要盯住这里，挑一句最适合当下气氛的。
        </p>
      </div>

      <RecorderControls onTranscript={handleTranscript} disabled={!bootstrapped || !sessionId} />

      <section className="panel recommendations-panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">当前推荐</p>
            <h2>给正在发生的对话一个更好的落点</h2>
          </div>
        </div>

        <div className="summary-band">
          <div>
            <span>最近五分钟摘要</span>
            <strong>{snapshot?.summary || (loading ? '正在等待首轮分析…' : '等待新的对话内容。')}</strong>
          </div>
          <div>
            <span>关键词</span>
            <strong>{snapshot?.keywords?.join(' / ') || '暂无'}</strong>
          </div>
        </div>

        <div className="quote-grid">
          {(snapshot?.recommendations || []).length === 0 && (
            <p className="empty-copy">还没有推荐内容。先说话，或者用速记补几句文本。</p>
          )}
          {(snapshot?.recommendations || []).map((item) => (
            <QuoteCard key={item.quote_id} item={item} onFavorite={handleFavorite} />
          ))}
        </div>
      </section>

      <TranscriptPreview chunks={chunks} />
    </div>
  )
}
