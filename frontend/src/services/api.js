const BASE_HEADERS = {
  'Content-Type': 'application/json',
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: BASE_HEADERS,
    ...options,
  })

  if (!response.ok) {
    const payload = await response.text()
    throw new Error(payload || `Request failed: ${response.status}`)
  }

  return response.json()
}

export const api = {
  bootstrap() {
    return request('/api/bootstrap')
  },
  createSession(title) {
    return request('/api/sessions', {
      method: 'POST',
      body: JSON.stringify({ title }),
    })
  },
  getSession(sessionId) {
    return request(`/api/sessions/${sessionId}`)
  },
  addChunk(sessionId, payload) {
    return request(`/api/sessions/${sessionId}/chunks`, {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
  analyze(sessionId) {
    return request(`/api/sessions/${sessionId}/analyze`, {
      method: 'POST',
    })
  },
  listQuotes() {
    return request('/api/quotes')
  },
  importQuotes(items) {
    return request('/api/quotes/import', {
      method: 'POST',
      body: JSON.stringify(items),
    })
  },
  listFavorites() {
    return request('/api/favorites')
  },
  addFavorite(payload) {
    return request('/api/favorites', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
}
