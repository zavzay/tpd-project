import { useState, useEffect, useRef } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { 
  FaArrowLeft, FaHeart, FaUtensils, FaExclamationTriangle, 
  FaStar, FaUserCircle, FaEye, FaCheck, FaInfoCircle, FaExchangeAlt
} from 'react-icons/fa'
import { Helmet } from 'react-helmet-async'

export default function RecipeDetail() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [recipe, setRecipe] = useState(null)
  const [adaptedData, setAdaptedData] = useState(null)
  const [similar, setSimilar] = useState([])
  const [loading, setLoading] = useState(true)

  const [servings, setServings] = useState(1)
  const [selectedAllergens, setSelectedAllergens] = useState([])
  const [saving, setSaving] = useState(false)
  const [isSaved, setIsSaved] = useState(false)

  const [reviews, setReviews] = useState([])
  const [rating, setRating] = useState(5)
  const [reviewText, setReviewText] = useState('')

  const token = localStorage.getItem('tpd_token')
  const fetchedIdRef = useRef(null)

  useEffect(() => {
    if (fetchedIdRef.current === id) return
    fetchedIdRef.current = id
    setLoading(true)

    fetch(`/api/v1/recipes/${id}`)
      .then(res => res.ok ? res.json() : Promise.reject('Не найден'))
      .then(data => {
        setRecipe(data)
        setServings(data.baseServings || 1)
      })

    fetch(`/api/v1/recipes/${id}/reviews`)
      .then(res => res.json())
      .then(data => setReviews(data))

    fetch('/api/v1/saved-recipes', { headers: { 'Authorization': `Bearer ${token}` } })
      .then(res => res.ok ? res.json() : { items: [] })
      .then(data => {
        const found = (data.items || []).some(item => item.recipeId === parseInt(id))
        setIsSaved(found)
      })

    fetch(`/api/v1/recipes/${id}/similar`)
      .then(res => res.json())
      .then(data => setSimilar(data))
      .finally(() => setLoading(false))
  }, [id, token])

  useEffect(() => {
    if (!recipe) return
    fetch(`/api/v1/recipes/${id}/adapt`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ servings: parseInt(servings), allergens: selectedAllergens })
    })
      .then(res => res.json())
      .then(data => setAdaptedData(data))
  }, [recipe, servings, selectedAllergens, id, token])

  const handleAllergenToggle = (code) => {
    setSelectedAllergens(prev => prev.includes(code) ? prev.filter(c => c !== code) : [...prev, code])
  }

  const handleSave = () => {
    if (isSaved) { navigate('/saved'); return }
    setSaving(true)
    fetch('/api/v1/saved-recipes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ recipeId: recipe.id, servings: parseInt(servings), allergens: selectedAllergens })
    })
    .then(res => {
      if (res.ok) {
        setIsSaved(true)
        setRecipe(prev => ({ ...prev, likes: (prev.likes || 0) + 1 }))
      }
    })
    .finally(() => setSaving(false))
  }

  const submitReview = (e) => {
    e.preventDefault()
    if (!reviewText.trim()) return
    fetch(`/api/v1/recipes/${id}/reviews`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ rating: parseInt(rating), text: reviewText })
    })
    .then(res => res.ok ? res.json() : Promise.reject('Ошибка'))
    .then(newReview => {
      setReviews([newReview, ...reviews])
      setReviewText('')
      setRecipe(prev => {
        const newCount = (prev.reviewsCount || 0) + 1
        const newAvg = (((prev.avgRating || 0) * (prev.reviewsCount || 0)) + parseInt(rating)) / newCount
        return { ...prev, reviewsCount: newCount, avgRating: parseFloat(newAvg.toFixed(1)) }
      })
    })
  }

  if (loading || !recipe || !adaptedData) return <div className="loader">Загрузка рецепта...</div>

  const allAllergens = [...new Set(recipe.ingredients.flatMap(i => i.allergens))]
  const bgImage = recipe.imageUrl || 'https://images.unsplash.com/photo-1495521821757-a1efb6729352?q=80&w=1920&auto=format&fit=crop'
  const hasIngredients = adaptedData.ingredients && adaptedData.ingredients.length > 0

  return (
    <>
    <Helmet>
      <title>{recipe.title} · Smart Recipe</title>
    </Helmet>

    <div className="recipe-detail-page" style={{ backgroundImage: `url(${bgImage})` }}>
      <div className="recipe-detail-overlay">
        <div className="page animate-fade-in">
          <Link to="/" className="btn-back"><FaArrowLeft /> Назад к рецептам</Link>

          <div className="detail-header" style={{ marginBottom: '30px' }}>
            <h1 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>{recipe.title}</h1>
            {recipe.authorNickname && (
              <p style={{ marginTop: '10px', fontSize: '1rem' }}>
                Автор: <Link to={`/profiles/${recipe.authorNickname}`} style={{ fontWeight: 'bold' }}>{recipe.authorName || recipe.authorNickname}</Link>
              </p>
            )}

            <div className="card-meta" style={{ marginTop: '15px', fontSize: '0.95rem' }}>
              <span><FaStar color="var(--primary)"/> {recipe.avgRating || 0} ({recipe.reviewsCount || 0} отзывов)</span>
              <span><FaEye /> {recipe.views || 0}</span>
              <span><FaHeart color="var(--danger)"/> {recipe.likes || 0}</span>
            </div>

            <p className="subtitle mt-4" style={{ fontSize: '1.1rem', maxWidth: '800px', color: 'var(--text-main)' }}>
              {recipe.description}
            </p>
          </div>

          <div className="detail-grid">
            <div className="settings-panel card">
              <h3><FaUtensils /> Настройки</h3>

              <div className="form-group mt-4">
                <label>Количество порций:</label>
                <input type="number" min="1" max="100" value={servings} onChange={e => setServings(e.target.value)} />
              </div>

              <div className="form-group">
                <label>Исключить аллергены:</label>
                {allAllergens.length === 0 ? (
                  <p className="text-muted" style={{ fontSize: '0.85rem', marginTop: '6px' }}>
                    {hasIngredients
                      ? 'В этом рецепте нет аллергенов.'
                      : 'В этом рецепте нет ингредиентов.'}
                  </p>
                ) : (
                  <div className="allergen-tags">
                    {allAllergens.map(code => (
                      <button
                        key={code} type="button"
                        className={`tag ${selectedAllergens.includes(code) ? 'active' : ''}`}
                        onClick={() => handleAllergenToggle(code)}
                      >
                        {code}
                      </button>
                    ))}
                  </div>
                )}
                {allAllergens.length > 0 && selectedAllergens.length === 0 && (
                  <p className="text-muted" style={{ fontSize: '0.8rem', marginTop: '8px', display: 'flex', gap: '6px', alignItems: 'center' }}>
                    <FaInfoCircle /> Выберите аллергены — замены появятся в списке
                  </p>
                )}
              </div>

              <button onClick={handleSave} className="btn-primary w-full mt-4" disabled={saving} style={isSaved ? { background: 'var(--success)' } : {}}>
                {isSaved ? <><FaCheck /> В избранном</> : <><FaHeart /> {saving ? 'Сохранение...' : 'Сохранить'}</>}
              </button>
            </div>

            <div className="content-panel">
              <div className="card">
                <h3>Ингредиенты</h3>

                {adaptedData.warnings && adaptedData.warnings.length > 0 && (
                  <div style={{
                    background: 'rgba(211, 47, 47, 0.1)',
                    border: '1px solid var(--danger)',
                    borderRadius: 'var(--radius-sm)',
                    padding: '12px 14px',
                    marginTop: '12px',
                    marginBottom: '16px',
                    fontSize: '0.9rem',
                  }}>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
                      <FaExclamationTriangle style={{ color: 'var(--danger)', marginTop: '3px', flexShrink: 0 }} />
                      <div>
                        {adaptedData.warnings.map((w, i) => (
                          <p key={i} style={{ margin: i > 0 ? '6px 0 0' : 0 }}>{w}</p>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {!hasIngredients ? (
                  <p className="text-muted" style={{ marginTop: '16px' }}>В этом рецепте пока нет ингредиентов.</p>
                ) : (
                  <ul className="ingredients-list">
                    {adaptedData.ingredients.map((ing, i) => {
                      const isSubstituted = ing.substitutionStatus === 'applied' && ing.original
                      const isNotFound = ing.substitutionStatus === 'notFound'

                      return (
                        <li key={i} style={{ padding: '14px 0', borderBottom: '1px solid var(--border)' }}>
                          {/* Строка: ИНГРЕДИЕНТ — КОЛИЧЕСТВО */}
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap', flex: 1 }}>
                              {isSubstituted ? (
                                <>
                                  <span style={{ color: 'var(--text-muted)', textDecoration: 'line-through', fontSize: '0.95rem' }}>
                                    {ing.original.name}
                                  </span>
                                  <FaExchangeAlt style={{ color: 'var(--primary)', fontSize: '0.8rem' }} />
                                  <span className="ing-name" style={{ color: 'var(--primary)', fontWeight: 700 }}>
                                    {ing.name}
                                  </span>
                                </>
                              ) : (
                                <span className="ing-name">{ing.name}</span>
                              )}

                              {isNotFound && (
                                <span className="badge badge-danger" style={{ fontSize: '0.7rem' }}>
                                  <FaExclamationTriangle /> без замены
                                </span>
                              )}
                            </div>

                            <div style={{ whiteSpace: 'nowrap', display: 'flex', alignItems: 'center', gap: '8px' }}>
                              {isSubstituted ? (
                                <>
                                  <span style={{ color: 'var(--text-muted)', textDecoration: 'line-through', fontSize: '0.9rem' }}>
                                    {ing.original.amount.toFixed(1)} {ing.original.unit}
                                  </span>
                                  <span className="ing-amount" style={{ color: 'var(--primary)', fontWeight: 700 }}>
                                    {ing.amount.toFixed(1)} {ing.unit}
                                  </span>
                                </>
                              ) : (
                                <span className="ing-amount">{ing.amount.toFixed(1)} {ing.unit}</span>
                              )}
                            </div>
                          </div>

                          {/* Объяснение замены */}
                          {isSubstituted && ing.substitution && (
                            <div style={{
                              marginTop: '10px',
                              padding: '10px 14px',
                              background: 'rgba(124, 144, 112, 0.12)',
                              borderRadius: 'var(--radius-sm)',
                              borderLeft: '3px solid var(--primary)',
                            }}>
                              <p style={{ fontSize: '0.85rem', marginBottom: '4px' }}>
                                <strong>Почему так:</strong> {ing.substitution.tasteExplanation}
                              </p>
                              {ing.substitution.sourceTitle && (
                                <p className="text-muted" style={{ fontSize: '0.75rem', fontStyle: 'italic' }}>
                                  Источник: {ing.substitution.sourceTitle}
                                </p>
                              )}
                              {ing.substitution.warnings && ing.substitution.warnings.length > 0 && (
                                <p style={{ fontSize: '0.8rem', color: 'var(--danger)', marginTop: '4px' }}>
                                  ⚠ {ing.substitution.warnings.join('; ')}
                                </p>
                              )}
                            </div>
                          )}

                          {isNotFound && (
                            <p className="text-muted" style={{ fontSize: '0.85rem', marginTop: '6px' }}>
                              Безопасной замены в базе нет. Рекомендуем исключить этот ингредиент или проконсультироваться со специалистом.
                            </p>
                          )}
                        </li>
                      )
                    })}
                  </ul>
                )}

                {adaptedData.disclaimer && (
                  <p className="text-muted" style={{ fontSize: '0.75rem', marginTop: '16px', paddingTop: '12px', borderTop: '1px solid var(--border)', fontStyle: 'italic' }}>
                    {adaptedData.disclaimer}
                  </p>
                )}
              </div>

              <div className="card mt-4">
                <h3>Приготовление</h3>
                {adaptedData.steps && adaptedData.steps.length > 0 ? (
                  <ol className="steps-list">
                    {adaptedData.steps.map((step, i) => <li key={i}>{step}</li>)}
                  </ol>
                ) : (
                  <p className="text-muted">Шаги приготовления пока не добавлены.</p>
                )}
              </div>
            </div>
          </div>

          {/* Отзывы */}
          <div className="reviews-section mt-4" style={{ marginTop: '40px' }}>
            <h2>Отзывы</h2>
            <form onSubmit={submitReview} className="card form mt-4 mb-4">
              <div className="form-group flex-row" style={{ display: 'flex', gap: '15px', flexWrap: 'wrap' }}>
                <div style={{ flex: '0 0 150px' }}>
                  <label>Оценка:</label>
                  <select value={rating} onChange={e => setRating(e.target.value)}>
                    <option value="5">5 - Отлично</option>
                    <option value="4">4 - Хорошо</option>
                    <option value="3">3 - Нормально</option>
                    <option value="2">2 - Плохо</option>
                    <option value="1">1 - Ужасно</option>
                  </select>
                </div>
                <div style={{ flex: '1', minWidth: '200px' }}>
                  <label>Комментарий:</label>
                  <input type="text" placeholder="Поделитесь впечатлениями..." value={reviewText} onChange={e => setReviewText(e.target.value)} />
                </div>
              </div>
              <button type="submit" className="btn-primary" disabled={!reviewText.trim()}>Оставить отзыв</button>
            </form>

            <div className="reviews-list">
              {reviews.map(rev => (
                <div key={rev.id} className="card review-card" style={{ display: 'flex', gap: '15px', marginBottom: '15px' }}>
                  {rev.userAvatar ? (
                    <img src={rev.userAvatar} alt="Avatar" className="avatar-img" style={{ width: '50px', height: '50px' }} />
                  ) : (
                    <div className="avatar" style={{ width: '50px', height: '50px', fontSize: '1.2rem' }}>{rev.userName?.[0]?.toUpperCase() || <FaUserCircle />}</div>
                  )}
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      {rev.userNickname ? (
                        <Link to={`/profiles/${rev.userNickname}`} style={{ fontWeight: 'bold' }}>{rev.userName || 'Пользователь'}</Link>
                      ) : (
                        <strong>{rev.userName || 'Пользователь'}</strong>
                      )}
                      <span className="badge badge-success">{rev.rating} <FaStar /></span>
                    </div>
                    <p style={{ marginTop: '5px' }}>{rev.text}</p>
                    <span className="text-muted" style={{ fontSize: '0.8rem' }}>{new Date(rev.createdAt).toLocaleString()}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Похожие */}
          {similar.length > 0 && (
            <div className="similar-section mt-4" style={{ marginTop: '50px' }}>
              <h2>Похожие рецепты</h2>
              <div className="grid mt-4">
                {similar.map(rec => (
                  <Link to={`/recipe/${rec.id}`} key={rec.id} className="card recipe-card">
                    <div className="card-image" style={{ backgroundImage: `url(${rec.imageUrl})` }} />
                    <div className="card-content">
                      <h3>{rec.title}</h3>
                      <div className="card-meta">
                        <span><FaStar color="var(--primary)"/> {rec.avgRating}</span>
                        <span><FaEye /> {rec.views}</span>
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
    </>
  )
}