import React, { useState } from 'react';
import { RUSSIAN_DATA } from '../data/russianData';
import { speakRussianText } from '../utils/csvExport';

export default function FlashcardsTab() {
  const [filterLevel, setFilterLevel] = useState('all');
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);

  const cards =
    filterLevel === 'all'
      ? RUSSIAN_DATA.flashcards
      : RUSSIAN_DATA.flashcards.filter(
          (c) => c.level.toUpperCase() === filterLevel.toUpperCase()
        );

  const safeIdx = cards.length > 0 ? index % cards.length : 0;
  const card = cards[safeIdx];

  const handleFilterChange = (e) => {
    setFilterLevel(e.target.value);
    setIndex(0);
    setFlipped(false);
  };

  const handlePrev = (e) => {
    e.stopPropagation();
    if (cards.length === 0) return;
    setFlipped(false);
    setIndex((safeIdx - 1 + cards.length) % cards.length);
  };

  const handleNext = (e) => {
    e.stopPropagation();
    if (cards.length === 0) return;
    setFlipped(false);
    setIndex((safeIdx + 1) % cards.length);
  };

  return (
    <section className="tab-content active">
      <div className="quiz-controls-bar">
        <div className="filter-group">
          <label htmlFor="fcFilterLevel" style={{ fontWeight: 700, color: 'var(--text-main)' }}>
            Cấp độ từ vựng:
          </label>
          <select
            id="fcFilterLevel"
            className="flat-select"
            value={filterLevel}
            onChange={handleFilterChange}
          >
            <option value="all">🌟 Tất cả các cấp độ</option>
            <option value="A1">🟢 Cấp độ A1</option>
            <option value="A2">🟡 Cấp độ A2</option>
            <option value="B1">🔵 Cấp độ B1</option>
            <option value="B2">🟣 Cấp độ B2 - C1</option>
          </select>
        </div>
        <div style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-muted)' }}>
          {cards.length > 0 ? `${safeIdx + 1} / ${cards.length}` : '0 / 0'}
        </div>
      </div>

      {card && (
        <div className="flashcards-container">
          <div
            className={`flashcard-wrapper ${flipped ? 'flipped' : ''}`}
            onClick={() => setFlipped(!flipped)}
          >
            <div className="flashcard-inner">
              <div className="flashcard-front">
                <span
                  className="level-badge"
                  style={{
                    backgroundColor: 'var(--color-periwinkle)',
                    position: 'absolute',
                    top: '1.25rem',
                    left: '1.25rem',
                  }}
                >
                  {card.level}
                </span>
                <button
                  type="button"
                  className="flat-btn flat-btn-outline flat-btn-sm"
                  style={{ position: 'absolute', top: '1.25rem', right: '1.25rem' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    speakRussianText(card.ru, 0.85);
                  }}
                >
                  🔊 Phát âm
                </button>
                <div className="fc-word">{card.stress || card.ru}</div>
                <div className="fc-ipa">{card.ipa}</div>
                <span className="fc-pos">{card.pos}</span>
                <p style={{ marginTop: '1.5rem', fontSize: '0.84rem', color: '#94a3b8' }}>
                  (Nhấp vào thẻ để xem nghĩa tiếng Việt &amp; ví dụ)
                </p>
              </div>

              <div className="flashcard-back">
                <div className="fc-meaning">{card.vn}</div>
                <div className="fc-example">Ví dụ: &ldquo;{card.ex}&rdquo;</div>
                <p style={{ marginTop: '1.5rem', fontSize: '0.84rem', color: '#94a3b8' }}>
                  (Nhấp để quay lại mặt trước)
                </p>
              </div>
            </div>
          </div>

          <div className="flashcard-controls">
            <button type="button" className="flat-btn flat-btn-outline" onClick={handlePrev}>
              ⬅️ Từ trước
            </button>
            <button
              type="button"
              className="flat-btn flat-btn-primary"
              onClick={(e) => {
                e.stopPropagation();
                speakRussianText(card.ru, 0.85);
              }}
            >
              🔊 Nghe phát âm (Voice)
            </button>
            <button type="button" className="flat-btn flat-btn-outline" onClick={handleNext}>
              Từ tiếp theo ➡️
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

