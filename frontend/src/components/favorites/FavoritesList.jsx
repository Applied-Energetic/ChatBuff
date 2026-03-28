export default function FavoritesList({ favorites, quoteMap }) {
  return (
    <div className="stack-list">
      {favorites.length === 0 && <p className="empty-copy">你还没有收藏内容。</p>}
      {favorites.map((favorite) => {
        const quote = quoteMap.get(favorite.quote_id)
        return (
          <article key={favorite.id} className="list-card">
            <div className="list-card-head">
              <strong>{quote?.source_title || '未知来源'}</strong>
              <span>{quote?.author || 'Unknown'}</span>
            </div>
            <blockquote>{quote?.text || '内容缺失'}</blockquote>
            {favorite.note && <p className="support-copy">{favorite.note}</p>}
          </article>
        )
      })}
    </div>
  )
}
