import React, { useEffect, useRef, useState } from 'react';

function renderBotMarkdown(text) {
  const escaped = String(text ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
  return escaped
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}

export default function FloatingBot({ isOpen, onToggle, pendingQuery, onClearPendingQuery }) {
  const [mode, setMode] = useState('chat');
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Привет! Tôi là **Trợ lý AI Tiếng Nga** tích hợp kho tài liệu `Ngôn ngữ Nga 🇷🇺`.\nBạn có thể hỏi tôi về **ngữ pháp (6 cách, thể động từ, phát âm)** hoặc chuyển sang tab **📖 Tra Từ điển** để tra từ Nga-Việt!',
      sources: [],
    },
  ]);
  const msgEndRef = useRef(null);

  useEffect(() => {
    msgEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, busy, isOpen]);

  const sendMessage = async (msgText, overrideMode = null) => {
    const clean = (msgText || '').trim();
    if (!clean || busy) return;
    const activeMode = overrideMode || mode;
    if (overrideMode) setMode(overrideMode);

    setBusy(true);
    const nextHistory = [...messages, { role: 'user', text: clean, sources: [] }];
    setMessages(nextHistory);

    try {
      const resp = await fetch('/api/bot/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: clean,
          mode: activeMode,
          history: nextHistory.slice(-6).map((m) => ({ role: m.role, content: m.text })),
        }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: data.reply || 'Không có phản hồi từ trợ lý.',
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: `Không thể kết nối tới Agent (${err.message}). Hãy chạy server bằng \`python serve.py\`.`,
          sources: [],
        },
      ]);
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    if (pendingQuery && isOpen) {
      const q = pendingQuery;
      onClearPendingQuery();
      sendMessage(q, 'chat');
    }
  }, [pendingQuery, isOpen]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || busy) return;
    const val = input.trim();
    setInput('');
    sendMessage(val);
  };

  return (
    <>
      <button
        type="button"
        id="botFloatingBtn"
        className="bot-floating-btn"
        onClick={onToggle}
        title="Trợ lý AI Tiếng Nga & Tra từ điển"
      >
        <span className="bot-fab-icon">🤖</span>
        <span className="bot-fab-label">Trợ lý Nga</span>
      </button>

      <aside className={`bot-chat-box ${isOpen ? 'open' : ''}`} aria-hidden={!isOpen}>
        <div className="bot-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <span style={{ fontSize: '1.5rem' }}>🇷🇺</span>
            <div>
              <div style={{ fontWeight: 700, fontSize: '1rem', lineHeight: 1.2 }}>
                Trợ lý Tiếng Nga AI
              </div>
              <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.85)' }}>
                Vector DB (Ngôn ngữ Nga 🇷🇺) &amp; Từ điển
              </div>
            </div>
          </div>
          <button type="button" className="bot-close-btn" onClick={onToggle} title="Đóng">
            ✕
          </button>
        </div>

        <div className="bot-mode-bar">
          <button
            type="button"
            className={`bot-mode-btn ${mode === 'chat' ? 'active' : ''}`}
            onClick={() => setMode('chat')}
          >
            💬 Hỏi đáp Tiếng Nga
          </button>
          <button
            type="button"
            className={`bot-mode-btn ${mode === 'dictionary' ? 'active' : ''}`}
            onClick={() => setMode('dictionary')}
          >
            📖 Tra Từ điển
          </button>
        </div>

        <div className="bot-quick-chips">
          <button
            type="button"
            className="bot-chip"
            onClick={() => sendMessage('Cách 6 tiếng Nga dùng khi nào?', 'chat')}
          >
            Cách 6 dùng khi nào?
          </button>
          <button
            type="button"
            className="bot-chip"
            onClick={() => sendMessage('Phân biệt идти và ходить', 'chat')}
          >
            идти vs ходить
          </button>
          <button
            type="button"
            className="bot-chip"
            onClick={() => sendMessage('университет', 'dictionary')}
          >
            Tra: университет
          </button>
        </div>

        <div className="bot-messages">
          {messages.map((m, idx) => (
            <div key={idx} className={`bot-msg ${m.role}`}>
              <div
                className="bot-msg-bubble"
                dangerouslySetInnerHTML={{ __html: renderBotMarkdown(m.text) }}
              />
              {m.role === 'assistant' && m.sources && m.sources.length > 0 && (
                <div className="bot-msg-sources">
                  📚 Nguồn:{' '}
                  {m.sources
                    .slice(0, 2)
                    .map((s) => `${s.source} (tr.${s.page})`)
                    .join(', ')}
                </div>
              )}
            </div>
          ))}
          {busy && (
            <div className="bot-msg assistant">
              <div
                className="bot-msg-bubble"
                style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}
              >
                ⏳ Đang tra cứu Vector DB &amp; soạn câu trả lời...
              </div>
            </div>
          )}
          <div ref={msgEndRef} />
        </div>

        <form className="bot-input-bar" onSubmit={handleSubmit}>
          <input
            type="text"
            className="bot-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              mode === 'dictionary'
                ? 'Nhập từ tiếng Nga hoặc tiếng Việt để tra từ điển...'
                : 'Nhập câu hỏi ngữ pháp / phát âm tiếng Nga...'
            }
            autoComplete="off"
          />
          <button type="submit" className="bot-send-btn" disabled={busy}>
            Gửi
          </button>
        </form>
      </aside>
    </>
  );
}

