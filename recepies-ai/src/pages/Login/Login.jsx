import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { FaMagic, FaCheck } from 'react-icons/fa'

const LOGIN_URL = '/api/v1/auth/login'
const REGISTER_URL = '/api/v1/auth/register'

export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()

  const [isRegisterMode, setIsRegisterMode] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [nickname, setNickname] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // Состояния для галочек
  const [agreeTerms, setAgreeTerms] = useState(false)
  const [agreeData, setAgreeData] = useState(false)

  const handleAuth = async (e) => {
    e.preventDefault()
    setError('')

    // Проверка галочек только для режима регистрации
    if (isRegisterMode) {
      if (!agreeTerms || !agreeData) {
        setError('Необходимо согласиться со всеми юридическими документами.')
        return
      }
    }

    setLoading(true)

    const url = isRegisterMode ? REGISTER_URL : LOGIN_URL
    const body = isRegisterMode
      ? {
          email,
          password,
          displayName: displayName.trim() || null,
          nickname: nickname.trim() || null,
        }
      : { email, password }

    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(
          errData.error?.message || errData.detail || 'Ошибка авторизации'
        )
      }

      const data = await res.json()
      login(data.accessToken, data.user)
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // Сброс галочек при переключении режима
  const toggleMode = () => {
    setIsRegisterMode(!isRegisterMode)
    setError('')
    setAgreeTerms(false)
    setAgreeData(false)
  }

  return (
    <div
      className="flex-center"
      style={{ minHeight: '100vh', padding: '20px', background: 'var(--bg-base)' }}
    >
      <div className="card w-full max-w-md" style={{ padding: '40px 32px' }}>
        {/* Шапка */}
        <div style={{ textAlign: 'center', marginBottom: '28px' }}>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '64px',
              height: '64px',
              background: 'var(--primary)',
              borderRadius: '50%',
              marginBottom: '16px',
              color: 'var(--bg-base)',
            }}
          >
            <FaMagic size={28} />
          </div>
          <h1 style={{ fontSize: '1.8rem', marginBottom: '8px', fontWeight: 700 }}>
            {isRegisterMode ? 'Создать аккаунт' : 'Добро пожаловать'}
          </h1>
          <p className="text-muted" style={{ fontSize: '0.95rem' }}>
            {isRegisterMode
              ? 'Зарегистрируйтесь в Smart Recipe'
              : 'Войдите в Smart Recipe'}
          </p>
        </div>

        <form onSubmit={handleAuth}>
          {isRegisterMode && (
            <>
              <div className="form-group">
                <label>Имя (необязательно)</label>
                <input
                  type="text"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  placeholder="Иван Иванов"
                />
              </div>

              <div className="form-group">
                <label>Никнейм</label>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    border: '1px solid var(--border)',
                    borderRadius: 'var(--radius-md)',
                    background: 'var(--bg-base)',
                    padding: '0 12px',
                  }}
                >
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.95rem', whiteSpace: 'nowrap' }}>
                    /profiles/
                  </span>
                  <input
                    type="text"
                    value={nickname}
                    onChange={(e) =>
                      setNickname(e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, ''))
                    }
                    placeholder="username"
                    style={{ border: 'none', padding: '12px 4px', background: 'transparent' }}
                  />
                </div>
              </div>
            </>
          )}

          <div className="form-group">
            <label>Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>

          <div className="form-group">
            <label>
              Пароль{' '}
              {isRegisterMode && (
                <span className="text-muted" style={{ fontWeight: 400 }}>
                  (мин. 8 символов)
                </span>
              )}
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              minLength={isRegisterMode ? 8 : undefined}
            />
          </div>

          {/* Блок с юридическими галочками */}
          {isRegisterMode && (
            <div style={{ marginTop: '20px', marginBottom: '20px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              
              <label style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', cursor: 'pointer', fontSize: '0.85rem', color: 'var(--text-main)' }}>
                <input
                  type="checkbox"
                  checked={agreeTerms}
                  onChange={(e) => setAgreeTerms(e.target.checked)}
                  style={{ width: '18px', height: '18px', marginTop: '2px', accentColor: 'var(--primary)', cursor: 'pointer', flexShrink: 0 }}
                />
                <span style={{ fontWeight: 'normal', lineHeight: '1.4' }}>
                  Я принимаю <Link to="/legal/terms" target="_blank" style={{ color: 'var(--primary)', textDecoration: 'underline' }}>Пользовательское соглашение</Link> и <Link to="/legal/privacy" target="_blank" style={{ color: 'var(--primary)', textDecoration: 'underline' }}>Политику конфиденциальности</Link>
                </span>
              </label>

              <label style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', cursor: 'pointer', fontSize: '0.85rem', color: 'var(--text-main)' }}>
                <input
                  type="checkbox"
                  checked={agreeData}
                  onChange={(e) => setAgreeData(e.target.checked)}
                  style={{ width: '18px', height: '18px', marginTop: '2px', accentColor: 'var(--primary)', cursor: 'pointer', flexShrink: 0 }}
                />
                <span style={{ fontWeight: 'normal', lineHeight: '1.4' }}>
                  Я даю <Link to="/legal/consent" target="_blank" style={{ color: 'var(--primary)', textDecoration: 'underline' }}>согласие на обработку персональных данных</Link>
                </span>
              </label>

            </div>
          )}

          {error && (
            <div
              style={{
                padding: '12px 14px',
                borderRadius: 'var(--radius-md)',
                background: 'rgba(211, 47, 47, 0.1)',
                border: '1px solid var(--danger)',
                color: 'var(--danger)',
                fontSize: '0.9rem',
                marginBottom: '16px',
              }}
            >
              {error}
            </div>
          )}

          <button
            type="submit"
            className="btn-primary w-full"
            disabled={loading || (isRegisterMode && (!agreeTerms || !agreeData))}
            style={{ marginTop: '8px', opacity: (isRegisterMode && (!agreeTerms || !agreeData)) ? 0.6 : 1 }}
          >
            {loading ? 'Загрузка...' : isRegisterMode ? 'Создать аккаунт' : 'Войти'}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '24px' }}>
          <button
            type="button"
            onClick={toggleMode}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--primary)',
              fontSize: '0.95rem',
              cursor: 'pointer',
              textDecoration: 'underline',
              padding: 0,
            }}
          >
            {isRegisterMode ? 'Уже есть аккаунт? Войти' : 'Нет аккаунта? Зарегистрироваться'}
          </button>
        </div>
      </div>
    </div>
  )
}