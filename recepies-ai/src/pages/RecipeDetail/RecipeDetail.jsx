import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import './RecipeDetail.css'

export default function RecipeDetail() {
  const { id } = useParams()
  const [recipe, setRecipe] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const token = localStorage.getItem('tpd_token')
    fetch(`/api/v1/recipes/${id}`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    })
      .then(res => {
        if (!res.ok) throw new Error('Рецепт не найден')
        return res.json()
      })
      .then(data => setRecipe(data))
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="page"><p>Загрузка...</p></div>
  if (error) return <div className="page"><p className="error">{error}</p></div>
  if (!recipe) return null

  return (
    <div className="page">
      <Link to="/" className="back-link">← Назад к рецептам</Link>
      
      <div className="recipe-detail-header">
        <h1>{recipe.title}</h1>
        {recipe.imageUrl && <img src={recipe.imageUrl} alt={recipe.title} className="main-image" />}
        <p className="desc">{recipe.description}</p>
        <p><strong>Базовое количество порций:</strong> {recipe.baseServings}</p>
      </div>

      <div className="recipe-content">
        <div className="ingredients-section">
          <h2>Ингредиенты</h2>
          <ul>
            {recipe.ingredients.map((ing, index) => (
              <li key={index}>
                <strong>{ing.name}</strong> — {ing.amount} {ing.unit}
                {ing.allergens && ing.allergens.length > 0 && (
                  <span className="allergen-tag"> (Аллергены: {ing.allergens.join(', ')})</span>
                )}
              </li>
            ))}
          </ul>
        </div>

        <div className="steps-section">
          <h2>Приготовление</h2>
          <ol>
            {recipe.steps.map((step, index) => (
              <li key={index}>{step}</li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  )
}