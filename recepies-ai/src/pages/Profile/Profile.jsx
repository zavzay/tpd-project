import { useState, useEffect } from 'react'
import { useAuth } from '../../context/AuthContext'
import { useTheme } from '../../context/ThemeContext'
import { FaSun, FaMoon, FaDesktop } from 'react-icons/fa'

export default function Profile() {
  const { user, setUser, token } = useAuth()
  const { theme, setTheme } = useTheme()
  
  const [name, setName] = useState(user?.displayName || '')
  const [nickname, setNickname] = useState(user?.nickname || '')
  const [msg, setMsg] = useState('')
  const [loading, setLoading] = useState(false)

  // Если данные пользователя подгрузятся позже (например, при F5), обновляем стейты
  useEffect(() => {
    if (user) {
      setName(user.displayName || '')
      setNickname(user.nickname || '')
    }
  }, [user])

  const handleUpdate = (e) => {
    e.preventDefault()
    setLoading(true)
    setMsg('')

    fetch('/api/v1/auth/me', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ displayName: name, nickname: nickname })
    })
    .then(res => {
      if (!res.ok) throw new Error('Ошибка. Возможно, никнейм занят.')
      return res.json()
    })
    .then(data => {
      setUser(data)
      setMsg('Настройки успешно сохранены!')
    })
    .catch(err => setMsg(err.message))
    .finally(() => setLoading(false))
  }

  const handleAvatarUpload = (e) => {
    const file = e.target.files[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setLoading(true)
    fetch('/api/v1/auth/me/avatar', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    })
    .then(res => res.ok ? res.json() : Promise.reject('Ошибка загрузки'))
    .then(data => { setUser(data); setMsg('Аватарка обновлена!'); })
    .catch(() => setMsg('Не удалось загрузить аватарку'))
    .finally(() => setLoading(false))
  }

  return (
    <>
    <Helmet>
      <title>Настройки профиля · Smart Recipe</title>
    </Helmet>
    
    <div className="page animate-fade-in flex-center">
      <div className="card w-full max-w-md">
        <h2 className="text-center mb-4">Настройки профиля</h2>
        
        <div className="profile-header text-center">
          {user?.avatarUrl ? (
            <img src={user.avatarUrl} alt="Avatar" className="avatar-img avatar-large" />
          ) : (
            <div className="avatar avatar-large">{name?.[0] || user?.email[0].toUpperCase()}</div>
          )}
          <br/>
          <label className="btn-primary mt-2" style={{ cursor: 'pointer', display: 'inline-block' }}>
            Загрузить фото
            <input type="file" accept="image/*" onChange={handleAvatarUpload} style={{ display: 'none' }} />
          </label>
        </div>
        
        <form onSubmit={handleUpdate} className="form mt-4">
          <div className="form-group">
            <label>Отображаемое имя</label>
            <input value={name} onChange={e => setName(e.target.value)} placeholder="Иван Иванов" />
          </div>

          <div className="form-group">
            <label>Никнейм (ссылка на профиль)</label>
            <div style={{ display: 'flex', alignItems: 'center', gap: '5px', background: 'var(--bg)', padding: '0 15px', borderRadius: '8px', border: '1px solid var(--border)' }}>
              <span className="text-muted">/profiles/</span>
              <input 
                value={nickname} 
                onChange={e => setNickname(e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, ''))} 
                placeholder="username" 
                style={{ border: 'none', background: 'transparent', padding: '12px 0', boxShadow: 'none' }} 
              />
            </div>
            {/* Вот та самая строка с текущим ником */}
            <p className="text-muted" style={{ fontSize: '0.85rem', marginTop: '6px' }}>
              Сейчас: @{user?.nickname || 'не задан'}
            </p>
          </div>

          <div className="form-group mt-4">
            <label>Тема оформления</label>
            <div className="theme-switcher">
              <button type="button" className={`btn-icon ${theme === 'light' ? 'active' : ''}`} onClick={() => setTheme('light')} title="Светлая"><FaSun /></button>
              <button type="button" className={`btn-icon ${theme === 'dark' ? 'active' : ''}`} onClick={() => setTheme('dark')} title="Темная"><FaMoon /></button>
              <button type="button" className={`btn-icon ${theme === 'system' ? 'active' : ''}`} onClick={() => setTheme('system')} title="Системная"><FaDesktop /></button>
            </div>
          </div>

          <button type="submit" className="btn-primary w-full mt-4" disabled={loading}>
            {loading ? 'Сохранение...' : 'Сохранить изменения'}
          </button>
          {msg && <p className={`mt-2 text-center ${msg.includes('Ошибка') ? 'error' : 'success-text'}`}>{msg}</p>}
        </form>
      </div>
    </div>
    </>
  )
}