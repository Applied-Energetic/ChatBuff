import { Heart } from 'lucide-react'

export default function QuoteCard({ item, onFavorite }) {
  return (
    <article className="quote-card">
      <div className="quote-meta">
        <span>{item.source_title}</span>
        <span>{item.author}</span>
      </div>
      <blockquote>{item.quote_text}</blockquote>
      <p className="quote-rationale">{item.rationale}</p>
      <button className="favorite-button" onClick={() => onFavorite(item.quote_id)}>
        <Heart size={16} />
        <span>收藏这句</span>
      </button>
    </article>
  )
}
