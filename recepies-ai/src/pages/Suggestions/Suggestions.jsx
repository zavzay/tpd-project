import { useState } from 'react'

export default function Suggestions() {
  const [text, setText] = useState('')
  const [sent, setSent] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    // Тут должен быть запрос к вашему API отправки email
    // fetch('/api/v1/suggestions', { method: 'POST', body: JSON.stringify({text}) })
    setSent(true)
    setText('')
  }

  return (
    <div className="page animate-fade-in flex-center">
      <title>Предложить рецепт · Smart Recipe</title>
      <div className="card w-full max-w-lg text-center">
        <h2>Предложить рецепт</h2>
        <p className="text-muted">Есть идея блюда, которое мы должны добавить? Напишите нам!</p>
        
        {sent ? (
          <div className="success-box">Спасибо! Ваше предложение отправлено разработчикам.</div>
        ) : (
          <form onSubmit={handleSubmit} className="form mt-4">
            <textarea 
              rows="5" 
              placeholder="Например: Веганский борщ с тофу..."
              value={text} onChange={e => setText(e.target.value)} required
            />
            <button type="submit" className="btn-primary w-full">Отправить</button>
          </form>
        )}
      </div>
    </div>
  )
}