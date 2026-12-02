import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import './Login.css'

const LOGIN_URL = '/api/v1/auth/login' 
const REGISTER_URL = '/api/v1/auth/register'

export default function Login() {
  const navigate = useNavigate()
  const [isRegisterMode, setIsRegisterMode] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleAuth = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    const url = isRegisterMode ? REGISTER_URL : LOGIN_URL
    const body = isRegisterMode 
      ? { email, password, displayName: displayName.trim() || null }
      : { email, password }

    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      })

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || errData.error?.message || 'Ошибка авторизации')
      }

      const data = await res.json()
      localStorage.setItem('tpd_token', data.accessToken)
      navigate('/') // Перекидываем на главную после успеха
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-container">
      <h1>{isRegisterMode ? 'Регистрация' : 'Вход'}</h1>
      <form onSubmit={handleAuth} className="login-form">
        {isRegisterMode && (
          <>
            <label>Имя (необязательно):</label>
            <input type="text" value={displayName} onChange={e => setDisplayName(e.target.value)} />
          </>
        )}
        <label>Email:</label>
        <input type="email" value={email} onChange={e => setEmail(e.target.value)} required />
        <label>Пароль {isRegisterMode && '(мин. 8 симв.)'}:</label>
        <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
        
        {error && <p className="error">{error}</p>}
        
        <button type="submit" disabled={loading}>
          {loading ? 'Загрузка...' : (isRegisterMode ? 'Создать аккаунт' : 'Войти')}
        </button>
      </form>
      <button className="btn-link" onClick={() => { setIsRegisterMode(!isRegisterMode); setError(''); }}>
        {isRegisterMode ? 'Уже есть аккаунт? Войти' : 'Нет аккаунта? Зарегистрироваться'}
      </button>
    </div>
  )
}