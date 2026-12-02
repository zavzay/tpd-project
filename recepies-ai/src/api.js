const TOKEN_KEY = 'tpd_token'

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setToken = (t) => t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY)

export async function apiFetch(path, options = {}) {
  const headers = new Headers(options.headers || {})
  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)

  // Обратите внимание: мы добавляем /api в начало пути
  const res = await fetch(`/api${path}`, { ...options, headers })

  if (res.status === 401) {
    setToken(null)
    window.location.href = '/login' // редирект, если токен протух
    throw new Error('Unauthorized')
  }
  
  if (!res.ok) throw new Error(await res.text() || 'Ошибка сети')
  if (res.status === 204) return null
  
  return res.json()
}