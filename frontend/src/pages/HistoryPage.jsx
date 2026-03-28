import { useEffect, useState } from 'react'
import { api } from '../services/api'

export default function HistoryPage({ sessionId, bootstrapped }) {
  const [detail, setDetail] = useState(null)

  useEffect(() => {
    if (!bootstrapped || !sessionId) return
    api.getSession(sessionId).then(setDetail).catch(console.error)
  }, [bootstrapped, sessionId])

  return (
    <div className="page-grid single-column">
      <div className="page-copy">
        <p className="eyebrow">History</p>
        <h1>需要回看时，再看转写和记忆压缩。</h1>
      </div>

      <section className="panel">
        <div className="section-head compact">
          <div>
            <p className="eyebrow">转写记录</p>
            <h3>最近窗口</h3>
          </div>
        </div>
        <div className="stack-list">
          {(detail?.recent_chunks || []).map((chunk) => (
            <article key={chunk.id} className="list-card">
              <div className="list-card-head">
                <strong>
                  {chunk.start_time.toFixed(0)}s - {chunk.end_time.toFixed(0)}s
                </strong>
                <span>confidence {chunk.confidence}</span>
              </div>
              <p>{chunk.text}</p>
            </article>
          ))}
          {(detail?.recent_chunks || []).length === 0 && <p className="empty-copy">还没有转写记录。</p>}
        </div>
      </section>

      <section className="panel">
        <div className="section-head compact">
          <div>
            <p className="eyebrow">记忆文档</p>
            <h3>压缩结果</h3>
          </div>
        </div>
        <div className="stack-list">
          {(detail?.memory_documents || []).map((doc) => (
            <article key={doc.id} className="list-card">
              <div className="list-card-head">
                <strong>{doc.level}</strong>
                <span>
                  {doc.source_range_start.toFixed(0)}s - {doc.source_range_end.toFixed(0)}s
                </span>
              </div>
              <p>{doc.content}</p>
            </article>
          ))}
          {(detail?.memory_documents || []).length === 0 && <p className="empty-copy">还没有生成记忆文档。</p>}
        </div>
      </section>
    </div>
  )
}
