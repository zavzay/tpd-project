import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { FaSearch, FaStar, FaEye, FaHeart, FaUser, FaChevronLeft, FaChevronRight } from 'react-icons/fa'
import { Helmet } from 'react-helmet-async'

export default function Recipes() {
  const [recipes, setRecipes] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  
  // Пагинация
  const [page, setPage] = useState(1)
  const limit = 9

  const fetchRecipes = (query = '', pageNum = 1) => {
    setLoading(true)
    const offset = (pageNum - 1) * limit
    const url = `/api/v1/recipes?limit=${limit}&offset=${offset}${query ? `&search=${encodeURIComponent(query)}` : ''}`
    
    fetch(url)
      .then(res => {
        if (!res.ok) throw new Error('Не удалось загрузить рецепты')
        return res.json()
      })
      .then(data => setRecipes(data.items || []))
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchRecipes(search, page)
  }, [page])

  const handleSearch = (e) => {
    e.preventDefault()
    if (page !== 1) setPage(1)
    else fetchRecipes(search, 1)
  }

  return (
    <>
    <Helmet>
      <title>Smart Recipe · открой новые вкусы</title>
    </Helmet>

    <div className="page animate-fade-in">
      <div className="page-header">
        <h1>Откройте для себя вкусы</h1>
        <p className="text-muted">Ищите рецепты и адаптируйте их под свои аллергии</p>
      </div>

      <form onSubmit={handleSearch} className="search-container">
        <FaSearch className="search-icon" />
        <input 
          type="text" 
          placeholder="Поиск рецепта (например, 'суп')..." 
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button type="submit" className="btn-primary">Найти</button>
      </form>

      {loading ? <div className="loader">Загрузка...</div> : error ? <p className="error">{error}</p> : (
        <>
          <div className="grid">
            {recipes.map(recipe => (
              <Link to={`/recipe/${recipe.id}`} key={recipe.id} className="card recipe-card">
                <div 
                  className="card-image" 
                  style={{ backgroundImage: `url(${recipe.imageUrl || 'https://images.unsplash.com/photo-1495521821757-a1efb6729352?q=80&w=400&auto=format&fit=crop'})` }}
                >
                  <div className="card-badge">{recipe.baseServings} порций</div>
                </div>
                <div className="card-content">
                  <h3>{recipe.title}</h3>
                  
                  <div className="card-meta">
                    <span title="Рейтинг"><FaStar color="var(--primary)"/> {recipe.avgRating || 0} ({recipe.reviewsCount || 0})</span>
                    <span title="Просмотры"><FaEye /> {recipe.views || 0}</span>
                    <span title="В избранном"><FaHeart color="var(--danger)"/> {recipe.likes || 0}</span>
                  </div>
                  
                  <p className="text-muted" style={{ fontSize: '0.85rem', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    {recipe.description || 'Вкусное блюдо.'}
                  </p>
                  
                  {recipe.authorNickname && (
                    <div style={{ marginTop: '12px', fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <FaUser /> Автор: 
                      <span style={{ fontWeight: 'bold' }}>{recipe.authorName || recipe.authorNickname}</span>
                    </div>
                  )}
                </div>
              </Link>
            ))}
          </div>

          {recipes.length === 0 && <p className="text-muted text-center mt-4">Ничего не найдено.</p>}

          {/* Пагинация */}
          {recipes.length > 0 && (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '20px', marginTop: '40px' }}>
              <button 
                className="btn-icon" 
                disabled={page === 1} 
                onClick={() => setPage(p => p - 1)}
              >
                <FaChevronLeft />
              </button>
              <span style={{ fontWeight: 600 }}>Страница {page}</span>
              <button 
                className="btn-icon" 
                disabled={recipes.length < limit} 
                onClick={() => setPage(p => p + 1)}
              >
                <FaChevronRight />
              </button>
            </div>
          )}
        </>
      )}
    </div>
    </>
  )
}