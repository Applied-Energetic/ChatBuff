import { useEffect, useState } from 'react'
import ManualImportForm from '../components/imports/ManualImportForm'
import { api } from '../services/api'

export default function ImportsPage({ onQuoteCountChange }) {
  const [quotes, setQuotes] = useState([])

  async function refreshQuotes() {
    const payload = await api.listQuotes()
    setQuotes(payload.items || [])
    onQuoteCountChange((payload.items || []).length)
  }

  useEffect(() => {
    refreshQuotes().catch(console.error)
  }, [])

  async function handleSubmit(item) {
    await api.importQuotes([item])
    await refreshQuotes()
  }

  return (
    <div className="page-grid imports-layout">
      <div className="page-copy">
        <p className="eyebrow">Imports</p>
        <h1>先把稳定、可信、可审阅的金句沉淀到本地。</h1>
      </div>

      <ManualImportForm onSubmit={handleSubmit} />

      <section className="panel">
        <div className="section-head compact">
          <div>
            <p className="eyebrow">本地语料库</p>
            <h3>当前已入库内容</h3>
          </div>
        </div>
        <div className="stack-list">
          {quotes.map((quote) => (
            <article key={quote.id} className="list-card">
              <div className="list-card-head">
                <strong>{quote.source_title}</strong>
                <span>{quote.author}</span>
              </div>
              <blockquote>{quote.text}</blockquote>
              {quote.context && <p className="support-copy">{quote.context}</p>}
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}
