import { createContext, useContext, useState, useEffect } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(localStorage.getItem('tpd_token'))
  const [loading, setLoading] = useState(true)

  const fetchUser = async () => {
    const t = localStorage.getItem('tpd_token')
    if (!t) {
      setLoading(false)
      setUser(null)
      setToken(null)
      return
    }
    try {
      const res = await fetch('/api/v1/auth/me', { headers: { 'Authorization': `Bearer ${t}` } })
      if (res.status === 401) {
        localStorage.removeItem('tpd_token')
        setToken(null)
        setUser(null)
        return
      }
      const data = await res.json()
      setUser(data)
      setToken(t)
    } catch (e) {
      console.error('Auth refresh failed', e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchUser()
  }, [])

  // Обновляем данные при возврате на вкладку (например, после смены прав в БД)
  useEffect(() => {
    const onFocus = () => fetchUser()
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [])

  const login = (newToken, userData) => {
    localStorage.setItem('tpd_token', newToken)
    setToken(newToken)
    setUser(userData)
  }

  const logout = () => {
    localStorage.removeItem('tpd_token')
    setToken(null)
    setUser(null)
  }

  const isAdmin = !!(user?.isAdmin)

  return (
    <AuthContext.Provider value={{ user, setUser, token, login, logout, loading, isAdmin, refreshUser: fetchUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)