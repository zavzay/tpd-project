import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import Layout from './components/Layout'

import Login from './pages/Login/Login'
import Recipes from './pages/Recipes/Recipes'
import RecipeDetail from './pages/RecipeDetail/RecipeDetail'
import SavedRecipes from './pages/SavedRecipes/SavedRecipes'
import Profile from './pages/Profile/Profile'
import PublicProfile from './pages/PublicProfile/PublicProfile'
import Admin from './pages/Admin/Admin'
import Suggestions from './pages/Suggestions/Suggestions'

// Юридические страницы
import PrivacyPolicy from './pages/legal/PrivacyPolicy'
import UserAgreement from './pages/legal/UserAgreement'
import PersonalDataConsent from './pages/legal/PersonalDataConsent'

function ProtectedLayout() {
  const { user, loading } = useAuth()
  if (loading) return <div className="loader">Загрузка...</div>
  if (!user) return <Navigate to="/login" replace />
  return <Layout />
}

function AdminRoute({ children }) {
  const { user, loading, isAdmin } = useAuth()
  if (loading) return <div className="loader">Загрузка...</div>
  if (!user) return <Navigate to="/login" replace />
  if (!isAdmin) return <Navigate to="/" replace />
  return children
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            
            {/* Публичные юридические страницы */}
            <Route path="/legal/privacy" element={<PrivacyPolicy />} />
            <Route path="/legal/terms" element={<UserAgreement />} />
            <Route path="/legal/consent" element={<PersonalDataConsent />} />

            <Route element={<ProtectedLayout />}>
              <Route path="/" element={<Recipes />} />
              <Route path="/recipe/:id" element={<RecipeDetail />} />
              <Route path="/saved" element={<SavedRecipes />} />
              <Route path="/settings" element={<Profile />} />
              <Route path="/profiles/:nickname" element={<PublicProfile />} />
              <Route path="/suggestions" element={<Suggestions />} />
              <Route path="/admin" element={<AdminRoute><Admin /></AdminRoute>} />
            </Route>
            
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}