import { useEffect, useMemo, useState } from 'react'
import FavoritesList from '../components/favorites/FavoritesList'
import { api } from '../services/api'

export default function FavoritesPage({ onFavoriteCountChange }) {
  const [favorites, setFavorites] = useState([])
  const [quotes, setQuotes] = useState([])

  useEffect(() => {
    Promise.all([api.listFavorites(), api.listQuotes()])
      .then(([favoritePayload, quotePayload]) => {
        setFavorites(favoritePayload.items || [])
        setQuotes(quotePayload.items || [])
        onFavoriteCountChange((favoritePayload.items || []).length)
      })
      .catch(console.error)
  }, [])

  const quoteMap = useMemo(() => new Map(quotes.map((quote) => [quote.id, quote])), [quotes])

  return (
    <div className="page-grid single-column">
      <div className="page-copy">
        <p className="eyebrow">Favorites</p>
        <h1>把真正顺手的句子留住，形成自己的本地语料。</h1>
      </div>

      <section className="panel">
        <FavoritesList favorites={favorites} quoteMap={quoteMap} />
      </section>
    </div>
  )
}
