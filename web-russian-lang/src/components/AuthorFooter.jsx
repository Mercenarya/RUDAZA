import React from 'react';

export default function AuthorFooter() {
  return (
    <>
      <section className="author-section">
        <div className="author-card">
          <div className="author-badge">
            <span className="badge-ru">Разработчик и создатель сайта</span>
            <span className="badge-vn">Tác giả &amp; Thiết kế Website</span>
          </div>
          <div className="author-profile">
            <div className="author-avatar">👨‍💻</div>
            <div className="author-details">
              <h3 className="author-name">
                Tran Quoc Minh <span className="author-name-ru">(Чан Куок Минь)</span>
              </h3>
              <p className="author-title-bilingual">
                Веб-разработчик и дизайнер системы | Nhà phát triển &amp; Thiết kế hệ thống
              </p>
              <div className="author-contacts-grid">
                <div className="contact-item">
                  <span>📧</span>
                  <span className="contact-label-ru">Эл. почта:</span>
                  <a href="mailto:mtranquoc77@gmail.com" className="contact-link">
                    mtranquoc77@gmail.com
                  </a>
                </div>
                <div className="contact-item">
                  <span>🐙</span>
                  <span className="contact-label-ru">Гитхаб:</span>
                  <a
                    href="https://github.com/Mercenarya"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="contact-link"
                  >
                    github.com/Mercenarya
                  </a>
                </div>
                <div className="contact-item">
                  <span>📞</span>
                  <span className="contact-label-ru">Телефон:</span>
                  <a href="tel:0766709535" className="contact-link">
                    0766709535 (+84 766 709 535)
                  </a>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <footer className="app-footer">
        <div className="header-container" style={{ justifyContent: 'center', textAlign: 'center' }}>
          <div>
            <p>🇷🇺 РусьEdu — Ứng dụng Học Tiếng Nga Toàn Diện (ReactJS) | Thiết kế theo Template Eduplore</p>
            <p style={{ marginTop: '0.35rem', fontSize: '0.82rem' }}>
              Kho học liệu chuẩn: Дорога в Россию, Поехали!, Точка Ру, Чистая грамматика &amp; Bộ đề TRKI
            </p>
            <p style={{ marginTop: '0.35rem', fontSize: '0.84rem' }}>
              Người thiết kế &amp; phát triển:{' '}
              <strong>Tran Quoc Minh (Чан Куок Минь)</strong> &bull; GitHub:{' '}
              <a
                href="https://github.com/Mercenarya"
                target="_blank"
                rel="noopener noreferrer"
                style={{ color: 'var(--color-periwinkle-dark)', fontWeight: 700 }}
              >
                Mercenarya
              </a>
            </p>
          </div>
        </div>
      </footer>
    </>
  );
}

