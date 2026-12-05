import { Link } from 'react-router-dom'

export default function Footer() {
  const nowYear = new Date();

  return (
    <footer className="footer">
      <div className="footer-content">
        <div className="footer-section">
          <h4>Smart Recipe</h4>
          <p>Умные рецепты с учетом ваших аллергий и предпочтений.</p>
        </div>
        
        <div className="footer-section">
          <h4>Контакты</h4>
          <p><a href="mailto:support@smartrecipe.app">Email: support@smartrecipe.app</a></p>
          <p><a href="tel:+79788280997">Телефон: +7 (978) 828-09-97</a></p>
        </div>
        
        <div className="footer-section">
          <h4>Документы</h4>
          <p><Link to="/legal/privacy">Политика конфиденциальности</Link></p>
          <p><Link to="/legal/terms">Пользовательское соглашение</Link></p>
          <p><Link to="/legal/consent">Согласие на обработку данных</Link></p>
        </div>

        <div className="footer-section">
          <h4>Юридическая информация</h4>
          <p>Smart Recipe © {nowYear.getFullYear()}. Все права защищены.</p>
          <p className="text-muted" style={{ fontSize: '0.8rem', marginTop: '10px' }}>
            Сервис не является медицинским ресурсом. Проверяйте состав продуктов самостоятельно.
          </p>
        </div>
      </div>
    </footer>
  )
}