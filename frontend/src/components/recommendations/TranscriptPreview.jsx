export default function TranscriptPreview({ chunks }) {
  return (
    <section className="panel transcript-panel">
      <div className="section-head compact">
        <div>
          <p className="eyebrow">最近片段</p>
          <h3>只保留最有用的上下文</h3>
        </div>
      </div>
      <div className="transcript-list">
        {chunks.length === 0 && <p className="empty-copy">还没有新的转写内容。</p>}
        {chunks.slice(-6).map((chunk) => (
          <article key={chunk.id} className="transcript-row">
            <span className="time-tag">
              {chunk.start_time.toFixed(0)}s - {chunk.end_time.toFixed(0)}s
            </span>
            <p>{chunk.text}</p>
          </article>
        ))}
      </div>
    </section>
  )
}
