import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { FaStar, FaEye, FaHeart, FaUserFriends } from 'react-icons/fa'
import { Helmet } from 'react-helmet-async'

export default function PublicProfile() {
  const { nickname } = useParams()
  const [profile, setProfile] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    fetch(`/api/v1/users/${nickname}`)
      .then(res => {
        if (!res.ok) throw new Error('Профиль не найден')
        return res.json()
      })
      .then(data => setProfile(data))
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [nickname])

  if (loading) return <div className="page"><div className="loader">Загрузка профиля...</div></div>
  if (error) return <div className="page"><p className="error">{error}</p></div>
  if (!profile) return null

  return (
    <>
    <Helmet>
      <title>{profile.displayName} (@{profile.nickname}) · Smart Recipe</title>
    </Helmet>

    <div className="page animate-fade-in">
      {/* Красивая шапка профиля (Liquid Glass) */}
      <div className="profile-cover card">
        <div className="profile-cover-bg"></div>
        <div className="profile-cover-info">
          {profile.avatarUrl ? (
            <img src={profile.avatarUrl} alt="Avatar" className="avatar-img avatar-xl" />
          ) : (
            <div className="avatar avatar-xl">{profile.displayName?.[0]?.toUpperCase() || 'U'}</div>
          )}
          <div>
            <h2>{profile.displayName || `@${profile.nickname}`}</h2>
            <p className="text-muted">@{profile.nickname}</p>
            <p className="text-muted" style={{ marginTop: '5px', display: 'flex', alignItems: 'center', gap: '5px' }}>
              <FaUserFriends /> Рецептов: {profile.recipes?.length || 0}
            </p>
          </div>
        </div>
      </div>

      <h3 className="mt-4" style={{ fontSize: '1.5rem' }}>Рецепты автора</h3>
      <div className="grid mt-4">
        {profile.recipes?.map(recipe => (
          <Link to={`/recipe/${recipe.id}`} key={recipe.id} className="card recipe-card">
            <div 
              className="card-image" 
              style={{ 
                backgroundImage: `url(${recipe.imageUrl || 'https://images.unsplash.com/photo-1495521821757-a1efb6729352?q=80&w=400&auto=format&fit=crop'})` 
              }}
            ></div>
            <div className="card-content">
              <h3>{recipe.title}</h3>
              <div className="card-meta">
                <span><FaStar color="#fcc419"/> {recipe.avgRating || 0}</span>
                <span><FaEye color="#a855f7"/> {recipe.views || 0}</span>
                <span><FaHeart color="#ef4444"/> {recipe.likes || 0}</span>
              </div>
              <p>{recipe.description}</p>
            </div>
          </Link>
        ))}
        {(!profile.recipes || profile.recipes.length === 0) && (
          <p className="text-muted">Автор ещё не добавил рецептов.</p>
        )}
      </div>
    </div>
    </>
  )
}