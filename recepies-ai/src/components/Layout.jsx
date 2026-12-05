import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'
import Footer from './Footer'
import { 
  FaHome, FaHeart, FaMagic, FaSignOutAlt, FaUserShield, 
  FaCog, FaSun, FaMoon, FaDesktop, FaUserCircle
} from 'react-icons/fa'

export default function Layout() {
  const { user, logout, isAdmin } = useAuth()
  const { theme, setTheme } = useTheme()
  const navigate = useNavigate()
  const location = useLocation()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const isActive = (path) => (location.pathname === path ? 'active' : '')

  const toggleTheme = () => {
    if (theme === 'light') setTheme('dark')
    else if (theme === 'dark') setTheme('system')
    else setTheme('light')
  }

  const ThemeIcon = theme === 'light' ? FaSun : theme === 'dark' ? FaMoon : FaDesktop

  const isOwnProfile = user?.nickname && location.pathname === `/profiles/${user.nickname}`
  const profileLink = user?.nickname ? `/profiles/${user.nickname}` : '/settings'

  return (
    <div className="app-layout">
      <nav className="navbar">
        <Link to="/" className="nav-brand">
          <img src='logo.png' /> <span>Smart Recipe</span>
        </Link>
        
        <div className="nav-links">
          <Link to="/" className={isActive('/')}>
            <FaHome /> <span>Главная</span>
          </Link>
          <Link to="/saved" className={isActive('/saved')}>
            <FaHeart /> <span>Избранное</span>
          </Link>
          <Link to="/suggestions" className={isActive('/suggestions')}>
            <FaMagic /> <span>Идеи</span>
          </Link>
          
          {/* Кнопка админки: рендерится только если isAdmin === true */}
          {isAdmin && (
            <Link to="/admin" className={isActive('/admin')}>
              <FaUserShield /> <span>Админка</span>
            </Link>
          )}
        </div>

        <div className="nav-profile">
          <button onClick={toggleTheme} className="btn-icon" title={`Тема: ${theme}`}>
            <ThemeIcon />
          </button>

          {isOwnProfile ? (
            <Link to="/settings" className="profile-link" title="Настройки">
              <FaCog size={24} />
              <span className="nav-username">Настройки</span>
            </Link>
          ) : (
            <Link to={profileLink} className="profile-link" title="Мой профиль">
              {user?.avatarUrl ? (
                <img src={user.avatarUrl} alt="Avatar" className="avatar-img" />
              ) : (
                <div className="avatar">
                  {user?.displayName?.[0]?.toUpperCase() || user?.email?.[0]?.toUpperCase() || <FaUserCircle />}
                </div>
              )}
              <span className="nav-username">{user?.displayName || user?.nickname || 'Профиль'}</span>
            </Link>
          )}
          
          <button onClick={handleLogout} className="btn-logout" title="Выйти">
            <FaSignOutAlt />
          </button>
        </div>
      </nav>

      <main className="main-content" style={{ flex: 1 }}>
        <Outlet />
      </main>

      <Footer />
    </div>
  )
}