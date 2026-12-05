import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

export default function Admin() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    title: '', description: '', baseServings: 2, imageUrl: '', steps: ''
  })
  const [msg, setMsg] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    const token = localStorage.getItem('tpd_token')
    
    // Превращаем текст с новой строки в массив шагов
    const stepsArray = formData.steps.split('\n').filter(s => s.trim() !== '')

    fetch('/api/v1/recipes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ ...formData, baseServings: parseInt(formData.baseServings), steps: stepsArray })
    })
    .then(res => {
      if (res.ok) {
        setMsg('Рецепт успешно создан!')
        setTimeout(() => navigate('/'), 1500)
      } else {
        setMsg('Ошибка при создании (возможно, нет прав)')
      }
    })
  }

  return (
    <div className="page animate-fade-in">
      <h1>Админ-панель</h1>
      <p>Создание нового рецепта</p>
      
      <form onSubmit={handleSubmit} className="card form w-full max-w-lg mt-4">
        <div className="form-group">
          <label>Название</label>
          <input required value={formData.title} onChange={e => setFormData({...formData, title: e.target.value})} />
        </div>
        <div className="form-group">
          <label>Описание</label>
          <textarea value={formData.description} onChange={e => setFormData({...formData, description: e.target.value})} />
        </div>
        <div className="form-group">
          <label>Порции</label>
          <input type="number" required value={formData.baseServings} onChange={e => setFormData({...formData, baseServings: e.target.value})} />
        </div>
        <div className="form-group">
          <label>URL Картинки</label>
          <input value={formData.imageUrl} onChange={e => setFormData({...formData, imageUrl: e.target.value})} />
        </div>
        <div className="form-group">
          <label>Шаги (каждый с новой строки)</label>
          <textarea rows="5" required value={formData.steps} onChange={e => setFormData({...formData, steps: e.target.value})} />
        </div>
        <button type="submit" className="btn-primary w-full">Создать рецепт</button>
        {msg && <p className="success-text">{msg}</p>}
      </form>
    </div>
  )
}