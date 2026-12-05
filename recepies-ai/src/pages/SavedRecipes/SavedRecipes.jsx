import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { FaTrash, FaUtensils, FaStar } from 'react-icons/fa'
import { Helmet } from 'react-helmet-async'

export default function SavedRecipes() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const token = localStorage.getItem('tpd_token')

  const fetchSaved = () => {
    setLoading(true)
    fetch('/api/v1/saved-recipes', { headers: { 'Authorization': `Bearer ${token}` } })
      .then(res => res.json())
      .then(data => setItems(data.items || []))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchSaved() }, [])

  const handleDelete = (e, id) => {
    e.stopPropagation() // чтобы клик по крестику не открывал рецепт
    e.preventDefault()
    fetch(`/api/v1/saved-recipes/${id}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    }).then(() => fetchSaved())
  }

  return (
    <>
    <Helmet>
      <title>Избранное · Smart Recipe</title>
    </Helmet>
    
    <div className="page animate-fade-in">
      <div className="page-header">
        <h1>Мои рецепты</h1>
        <p className="text-muted">Сохранённые варианты с учётом аллергий и порций</p>
      </div>
      <title>Избранное · Smart Recipe</title>

      {loading && <div className="loader">Загрузка...</div>}

      {!loading && items.length === 0 && (
        <div className="card text-center" style={{ padding: '40px' }}>
          <p className="text-muted">Вы ещё ничего не сохранили.</p>
          <Link to="/" className="btn-primary mt-4" style={{ display: 'inline-flex' }}>Перейти к рецептам</Link>
        </div>
      )}

      {!loading && items.length > 0 && (
        <div className="list-container" style={{ display: 'flex', flexDirection: 'column', gap: '15px', marginTop: '20px' }}>
          {items.map(item => (
            <div 
              key={item.id} 
              className="card list-item" 
              style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer', transition: 'transform 0.15s' }}
              onClick={() => navigate(`/recipe/${item.recipeId}`)}
              onMouseEnter={e => e.currentTarget.style.transform = 'translateY(-2px)'}
              onMouseLeave={e => e.currentTarget.style.transform = 'translateY(0)'}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '15px', flex: 1 }}>
                <div style={{ background: 'var(--bg)', padding: '12px', borderRadius: '10px' }}>
                  <FaUtensils color="var(--primary)" />
                </div>
                <div>
                  <h3 style={{ marginBottom: '4px' }}>{item.title}</h3>
                  <p className="text-muted" style={{ fontSize: '0.85rem' }}>
                    <FaStar color="#fcc419" /> Порций: {item.targetServings}
                    {item.selectedAllergens?.length > 0 && (
                      <> · Аллергены: {item.selectedAllergens.join(', ')}</>
                    )}
                  </p>
                </div>
              </div>
              <button 
                onClick={(e) => handleDelete(e, item.id)} 
                className="btn-icon text-danger" 
                title="Удалить"
              >
                <FaTrash />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
    </>
  )
}