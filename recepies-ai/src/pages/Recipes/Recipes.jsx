import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './Recipes.css'

export default function Recipes() {
  const [recipes, setRecipes] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const navigate = useNavigate()

  // Запрос к API (бэкенд поддерживает ?search=...)
  const fetchRecipes = (query = '') => {
    setLoading(true)
    const token = localStorage.getItem('tpd_token')
    const url = `/api/v1/recipes${query ? `?search=${encodeURIComponent(query)}` : ''}`
    
    fetch(url, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    })
      .then(res => {
        if (!res.ok) throw new Error('Не удалось загрузить рецепты')
        return res.json()
      })
      .then(data => setRecipes(data.items || []))
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchRecipes()
  }, [])

  const handleSearch = (e) => {
    e.preventDefault()
    fetchRecipes(search)
  }

  const handleLogout = () => {
    localStorage.removeItem('tpd_token')
    navigate('/login')
  }

  return (
    <div className="page">
      <div className="header">
        <h1>Все рецепты</h1>
        <button onClick={handleLogout} className="btn-danger">Выйти</button>
      </div>

      <form onSubmit={handleSearch} className="search-bar">
        <input 
          type="text" 
          placeholder="Поиск по названию..." 
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button type="submit">Найти</button>
      </form>

      {loading && <p>Загрузка...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && !error && (
        <div className="recipes-grid">
          {recipes.map(recipe => (
            <Link to={`/recipe/${recipe.id}`} key={recipe.id} className="recipe-card">
              {recipe.imageUrl && <img src={recipe.imageUrl} alt={recipe.title} />}
              <div className="recipe-info">
                <h3>{recipe.title}</h3>
                <p>{recipe.description || 'Без описания'}</p>
                <span>Порций: {recipe.baseServings}</span>
              </div>
            </Link>
          ))}
          {recipes.length === 0 && <p>Ничего не найдено.</p>}
        </div>
      )}
    </div>
  )
}