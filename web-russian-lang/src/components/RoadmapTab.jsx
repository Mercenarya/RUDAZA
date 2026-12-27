import React, { useState } from 'react';
import { RUSSIAN_DATA } from '../data/russianData';
import { speakRussianText } from '../utils/csvExport';

export default function RoadmapTab({
  currentLevelId,
  currentLessonId,
  onSelectLevel,
  onSelectLesson,
  onStartQuiz,
  onOpenWritingPractice,
  onOpenBotWithQuery,
  onShowToast,
}) {
  const [searchQuery, setSearchQuery] = useState('');
  const [activeAlphaIdx, setActiveAlphaIdx] = useState(0);

  const currentLevel =
    RUSSIAN_DATA.levels.find((lvl) => lvl.id === currentLevelId) || RUSSIAN_DATA.levels[0];
  const currentLesson =
    currentLevel.lessons.find((l) => l.id === currentLessonId) || currentLevel.lessons[0];

  const handleHeroSearch = (e) => {
    e.preventDefault();
    const q = searchQuery.trim().toLowerCase();
    if (!q) {
      onShowToast('Nhập từ khóa cần tìm (ví dụ: Cách 6, Thể động từ, Bảng chữ cái)...');
      return;
    }

    for (const lvl of RUSSIAN_DATA.levels) {
      for (const lesson of lvl.lessons) {
        const haystack = `${lesson.title} ${lesson.subtitle} ${lesson.content}`.toLowerCase();
        if (haystack.includes(q)) {
          onSelectLevel(lvl.id, lesson.id);
          onShowToast(`Đã mở bài học phù hợp: ${lesson.title}`);
          setTimeout(() => {
            document.getElementById('lessonDetailContainer')?.scrollIntoView({
              behavior: 'smooth',
              block: 'start',
            });
          }, 80);
          return;
        }
      }
    }

    onOpenBotWithQuery(searchQuery.trim());
  };

  const alphaList = RUSSIAN_DATA.alphabet || [];
  const activeAlpha = alphaList[activeAlphaIdx] || alphaList[0];

  const handlePickAlpha = (idx) => {
    setActiveAlphaIdx(idx);
    if (alphaList[idx]?.word) {
      speakRussianText(alphaList[idx].word, 0.85);
    }
  };

  return (
    <section className="tab-content active">
      {/* HERO SECTION (Template-1 Eduplore Style) */}
      <div className="edu-hero">
        <div className="edu-hero-left">
          <h2 className="edu-hero-title">
            Khóa Học Tiếng Nga
            <br />
            Chuẩn Quốc Tế Từ
            <br />
            <span className="hero-highlight">Giáo Trình Nga..</span>
          </h2>
          <p className="edu-hero-desc">
            Hệ thống 32 bài học chuyên sâu từ A1 đến C1 biên soạn theo kho tài liệu MGU &amp; РУДН,
            kết hợp AI Agent chấm lỗi ngữ pháp và tra cứu Vector DB tức thì.
          </p>

          <form className="edu-hero-search" onSubmit={handleHeroSearch}>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Tìm bài học, ngữ pháp (vd: Cách 6, Thể động từ, Bảng chữ cái)..."
            />
            <button type="submit" className="flat-btn flat-btn-primary">
              Khám phá
            </button>
          </form>

          <div className="edu-partner-strip">
            <span className="partner-brand">🇷🇺 Дорога в Россию</span>
            <span className="partner-brand">📘 Поехали!</span>
            <span className="partner-brand">🎓 РУДН &amp; МГУ</span>
          </div>
          <div className="edu-hero-subnote">
            Tổng hợp từ hơn 54 giáo trình, đề thi TRKI &amp; tài liệu học thuật
          </div>
        </div>

        {/* 3x3 Asymmetric Pastel Mosaic Grid */}
        <div className="edu-hero-mosaic">
          <div
            className="mosaic-tile tile-pink leaf-tl"
            onClick={() => onSelectLevel('a1', 'a1_1')}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-ru">А – Я</span>
            <span className="mosaic-sub">33 Chữ cái</span>
          </div>
          <div
            className="mosaic-tile tile-yellow leaf-tr"
            onClick={() => onSelectLevel('a1', 'a1_9')}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-emoji">🏛️</span>
            <span className="mosaic-sub">6 Падежей</span>
          </div>
          <div
            className="mosaic-tile tile-mint leaf-br"
            onClick={() => onSelectLevel('a2', 'a2_5')}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-ru">НСВ / СВ</span>
            <span className="mosaic-sub">Thể động từ</span>
          </div>
          <div
            className="mosaic-tile tile-lavender leaf-bl"
            onClick={() => onSelectLevel('b1', 'b1_1')}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-emoji">🚶</span>
            <span className="mosaic-sub">Chuyển động</span>
          </div>
          <div
            className="mosaic-tile tile-sky leaf-center"
            onClick={onOpenWritingPractice}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-emoji">✍️</span>
            <span className="mosaic-sub">AI Sửa Lỗi</span>
          </div>
          <div
            className="mosaic-tile tile-peach leaf-play"
            onClick={() => onOpenBotWithQuery('')}
            style={{ cursor: 'pointer' }}
          >
            <span className="mosaic-play-btn">▶</span>
            <span className="mosaic-sub">Hỏi AI Bot</span>
          </div>
          <div className="mosaic-tile tile-amber leaf-bl">
            <span className="mosaic-ru">ТРКИ</span>
            <span className="mosaic-sub">A1 – C1</span>
          </div>
          <div className="mosaic-tile tile-blue leaf-tr">
            <span className="mosaic-emoji">📚</span>
            <span className="mosaic-sub">Vector DB</span>
          </div>
          <div className="mosaic-tile tile-rose leaf-br">
            <span className="mosaic-emoji">📊</span>
            <span className="mosaic-sub">Xuất CSV</span>
          </div>
        </div>
      </div>

      {/* PERIWINKLE FEATURE BANNER */}
      <div className="edu-feature-banner">
        <div className="edu-feature-item">
          <div className="edu-feature-icon icon-yellow">🏆</div>
          <div>
            <h4>Chuẩn Khung TRKI</h4>
            <p>Lộ trình 32 bài học bài bản từ nhập môn A1 tới học thuật C1.</p>
          </div>
        </div>
        <div className="edu-feature-item">
          <div className="edu-feature-icon icon-mint">📖</div>
          <div>
            <h4>Kho Học Liệu Thực Tế</h4>
            <p>3.684+ trích đoạn từ giáo trình Nga &amp; cho phép upload thêm tài liệu.</p>
          </div>
        </div>
        <div className="edu-feature-item">
          <div className="edu-feature-icon icon-lavender">🤖</div>
          <div>
            <h4>AI Agent Đồng Hành</h4>
            <p>Bot tra từ điển 24/7 và Agent chấm lỗi dịch Việt ➔ Nga chi tiết.</p>
          </div>
        </div>
      </div>

      {/* FEATURED COURSES / LEVELS HEADER */}
      <div className="edu-section-header">
        <div>
          <h3 className="edu-section-title">Lộ Trình Học Tập Nổi Bật</h3>
        </div>
        <p className="edu-section-desc">
          Chọn cấp độ phù hợp với mục tiêu của bạn để xem chi tiết bài giảng, bảng biến cách và bài
          tập thực hành.
        </p>
        <button
          type="button"
          className="flat-btn flat-btn-primary flat-btn-sm"
          onClick={() => onStartQuiz('all')}
        >
          Luyện tập
        </button>
      </div>

      {/* LEVEL CARDS */}
      <div className="level-nav-grid">
        {RUSSIAN_DATA.levels.map((level) => (
          <div
            key={level.id}
            className={`level-card ${level.id === currentLevel.id ? 'active' : ''}`}
            onClick={() => onSelectLevel(level.id)}
          >
            <span className="level-badge" style={{ backgroundColor: level.badgeColor }}>
              {level.code}
            </span>
            <h3>{level.name}</h3>
            <p>{level.desc}</p>
            <div
              style={{
                marginTop: '0.8rem',
                fontSize: '0.85rem',
                fontWeight: 700,
                color: 'var(--color-periwinkle-dark)',
              }}
            >
              📖 {level.lessons.length} bài học trọng tâm
            </div>
          </div>
        ))}
      </div>

      {/* LESSONS SIDEBAR + DETAIL */}
      <div className="lessons-layout">
        <aside className="lessons-sidebar">
          <h4 style={{ color: 'var(--text-main)', fontSize: '1.05rem' }}>
            Danh sách bài học ({currentLevel.code})
          </h4>
          <div className="lesson-list">
            {currentLevel.lessons.map((lesson) => (
              <button
                key={lesson.id}
                type="button"
                className={`lesson-item-btn ${lesson.id === currentLesson.id ? 'active' : ''}`}
                onClick={() => onSelectLesson(lesson.id)}
              >
                {lesson.title}
              </button>
            ))}
          </div>
        </aside>

        <article className="lesson-detail-card" id="lessonDetailContainer">
          <div className="lesson-detail-header">
            <div>
              <span
                className="level-badge"
                style={{ backgroundColor: currentLevel.badgeColor, marginBottom: '0.4rem' }}
              >
                {currentLevel.code}
              </span>
              <h2 style={{ fontSize: '1.55rem', color: 'var(--text-main)', marginBottom: '0.2rem' }}>
                {currentLesson.title}
              </h2>
              <div style={{ fontSize: '1.02rem', fontStyle: 'italic', color: 'var(--text-muted)' }}>
                {currentLesson.subtitle}
              </div>
            </div>
            <div>
              <button
                type="button"
                className="flat-btn flat-btn-success"
                onClick={() => onStartQuiz(currentLevel.code)}
              >
                ✏️ Luyện tập ngay ({currentLevel.code})
              </button>
            </div>
          </div>

          {currentLesson.id === 'a1_1' ? (
            <div className="lesson-detail-content">
              <h4>1. Bảng 33 chữ cái Cyrillic (Русский алфавит)</h4>
              <p>
                Bảng chữ cái tiếng Nga bao gồm <strong>33 chữ cái</strong>: 10 nguyên âm (5 nguyên
                âm cứng: А, О, У, Ы, Э; 5 nguyên âm mềm: Я, Ё, Ю, И, Е), 21 phụ âm và 2 ký hiệu
                không phát âm (ь - dấu mềm, ъ - dấu cứng).
              </p>

              <div className="alphabet-intro-box">
                <div style={{ marginBottom: '1rem' }}>
                  <h5 style={{ margin: 0, fontSize: '1.08rem', color: 'var(--text-main)' }}>
                    🔤 Bảng Chữ Cái Tương Tác 33 Chữ
                  </h5>
                  <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                    Nhấp vào từng chữ cái để <strong>nghe phát âm giọng đọc bản xứ</strong> và xem
                    phiên âm IPA &amp; cách đọc tiếng Việt:
                  </p>
                </div>

                <div className="alphabet-grid">
                  {alphaList.map((item, idx) => (
                    <button
                      key={item.num}
                      type="button"
                      className={`alpha-letter-card ${idx === activeAlphaIdx ? 'active' : ''}`}
                      onClick={() => handlePickAlpha(idx)}
                      title={`${item.name}: ${item.vn}`}
                    >
                      <span className="alpha-num">{item.num}</span>
                      <span className="alpha-char">
                        {item.upper} {item.lower}
                      </span>
                      <span className="alpha-name">{item.name}</span>
                    </button>
                  ))}
                </div>

                {activeAlpha && (
                  <div className="alphabet-detail-banner">
                    <span
                      style={{
                        fontSize: '2.1rem',
                        fontWeight: 800,
                        color: 'var(--color-periwinkle-dark)',
                      }}
                    >
                      {activeAlpha.upper} {activeAlpha.lower}
                    </span>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: '1.08rem', fontWeight: 700, color: 'var(--text-main)' }}>
                        Chữ cái {activeAlpha.upper} {activeAlpha.lower} - Tên: &ldquo;{activeAlpha.name}&rdquo; ({activeAlpha.type})
                      </div>
                      <div style={{ fontSize: '0.92rem', color: 'var(--text-muted)' }}>
                        <strong>Phiên âm IPA:</strong> <code>{activeAlpha.ipa}</code> &bull;{' '}
                        <strong>Cách đọc tiếng Việt:</strong> {activeAlpha.vn} &bull;{' '}
                        <strong>Từ ví dụ:</strong>{' '}
                        <span style={{ color: 'var(--color-periwinkle-dark)', fontWeight: 700 }}>
                          {activeAlpha.word}
                        </span>{' '}
                        <code>{activeAlpha.word_ipa}</code>: {activeAlpha.word_vn}
                      </div>
                    </div>
                    <button
                      type="button"
                      className="flat-btn flat-btn-success flat-btn-sm"
                      onClick={() => speakRussianText(activeAlpha.word, 0.85)}
                    >
                      🔊 Nghe phát âm
                    </button>
                  </div>
                )}
              </div>

              <h4 style={{ marginTop: '2rem' }}>2. Bảng tổng hợp 33 chữ cái đầy đủ</h4>
              <div style={{ overflowX: 'auto' }}>
                <table className="flat-table">
                  <thead>
                    <tr>
                      <th>STT</th>
                      <th>Chữ cái</th>
                      <th>Tên</th>
                      <th>IPA</th>
                      <th>Phiên âm Việt</th>
                      <th>Phân loại</th>
                      <th>Từ ví dụ</th>
                      <th>Nghĩa</th>
                    </tr>
                  </thead>
                  <tbody>
                    {alphaList.map((item) => (
                      <tr key={item.num}>
                        <td>{item.num}</td>
                        <td>
                          <strong>
                            {item.upper} {item.lower}
                          </strong>
                        </td>
                        <td>{item.name}</td>
                        <td>
                          <code>{item.ipa}</code>
                        </td>
                        <td>{item.vn}</td>
                        <td>{item.type}</td>
                        <td>
                          <strong>{item.word}</strong>
                        </td>
                        <td>{item.word_vn}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div
              className="lesson-detail-content"
              dangerouslySetInnerHTML={{ __html: currentLesson.content }}
            />
          )}
        </article>
      </div>
    </section>
  );
}

