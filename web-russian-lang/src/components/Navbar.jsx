import React from 'react';

const NAV_ITEMS = [
  { id: 'roadmap', label: 'Lộ trình & Bài học' },
  { id: 'practice', label: 'Luyện tập & Đề thi' },
  { id: 'flashcards', label: 'Flashcards' },
  { id: 'grammar', label: 'Bảng Ngữ pháp' },
  { id: 'history', label: 'Thống kê' },
  { id: 'excel', label: 'Excel Bài tập' },
  { id: 'system', label: 'Tài liệu & Hệ thống' },
];

export default function Navbar({ activeTab, onSwitchTab, onOpenWritingPractice, onToggleBot }) {
  return (
    <header className="app-header">
      <div className="header-container">
        <div className="logo-group" onClick={() => onSwitchTab('roadmap')} style={{ cursor: 'pointer' }}>
          <span className="flag-badge">🎓</span>
          <div>
            <h1 className="app-title">
              Русь<span style={{ color: 'var(--color-periwinkle)' }}>Edu</span>
            </h1>
            <div className="app-subtitle">Học Tiếng Nga Chuẩn TRKI</div>
          </div>
        </div>

        <nav>
          <ul className="nav-tabs">
            {NAV_ITEMS.map((item) => (
              <li key={item.id}>
                <button
                  type="button"
                  className={`nav-tab-btn ${activeTab === item.id ? 'active' : ''}`}
                  onClick={() => onSwitchTab(item.id)}
                >
                  {item.label}
                </button>
              </li>
            ))}
          </ul>
        </nav>

        <div className="header-actions">
          <button
            type="button"
            className="flat-btn flat-btn-outline flat-btn-sm"
            onClick={onOpenWritingPractice}
          >
            Luyện viết AI
          </button>
          <button
            type="button"
            className="flat-btn flat-btn-primary flat-btn-sm"
            onClick={onToggleBot}
          >
            Trợ lý Nga
          </button>
        </div>
      </div>
    </header>
  );
}

