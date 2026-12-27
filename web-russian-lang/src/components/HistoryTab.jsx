import React, { useEffect, useState } from 'react';
import { downloadCSV } from '../utils/csvExport';

export default function HistoryTab({ history, onClearHistory, onShowToast }) {
  const [excelStats, setExcelStats] = useState(null);
  const [evalReport, setEvalReport] = useState(null);
  const [evaluating, setEvaluating] = useState(false);

  const loadExcelStats = async () => {
    try {
      const resp = await fetch('/api/analytics/results');
      if (!resp.ok) return;
      const data = await resp.json();
      setExcelStats(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadExcelStats();
  }, []);

  const handleRunEvaluation = async () => {
    setEvaluating(true);
    try {
      const resp = await fetch('/api/analytics/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ history: history.slice(0, 10) }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setEvalReport(data);
      if (data.stats) setExcelStats(data.stats);
      onShowToast('Đã hoàn thành phân tích nhận xét & đề xuất cải thiện Agents!');
    } catch (err) {
      onShowToast(`Lỗi đánh giá: ${err.message}`);
    } finally {
      setEvaluating(false);
    }
  };

  const exportAllHistoryCSV = () => {
    if (!history || history.length === 0) {
      alert('Chưa có lịch sử làm bài để xuất CSV!');
      return;
    }
    const headers = [
      'Mã lần thi',
      'Thời gian thực hiện',
      'Cấp độ',
      'Số câu đúng',
      'Tổng số câu',
      'Tỷ lệ chính xác (%)',
      'Đánh giá',
    ];
    const rows = history.map((item) => [
      item.id,
      item.date,
      item.level,
      item.score,
      item.total,
      `${item.percentage}%`,
      item.percentage >= 66 ? 'ĐẠT' : 'CHƯA ĐẠT',
    ]);
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
    const fileName = `Lich_su_hoc_tieng_Nga_all_${timestamp}.csv`;
    downloadCSV(headers, rows, fileName);
    onShowToast(`📥 Đã xuất file CSV thành công: ${fileName}`);
  };

  const ev = evalReport?.evaluation;

  return (
    <section className="tab-content active">
      {/* ANALYTICS FROM data/results.xlsx + AI EVALUATION & AGENT IMPROVEMENT PROPOSALS */}
      <div className="history-card" style={{ marginBottom: '1.75rem' }}>
        <div className="history-header">
          <div>
            <h3 style={{ fontSize: '1.35rem', color: 'var(--text-main)' }}>
              📈 Thống Kê Từ <code>data/results.xlsx</code> &amp; Đánh Giá Cải Thiện Agents
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Tổng hợp bởi <code>utils/tools/analytics.py</code> &amp;{' '}
              <code>utils/tools/quiz_queue.py</code>, tự động đề xuất phương pháp cải thiện cho AI
              Agents.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button type="button" className="flat-btn flat-btn-outline flat-btn-sm" onClick={loadExcelStats}>
              🔄 Cập nhật số liệu
            </button>
            <button
              type="button"
              className="flat-btn flat-btn-primary"
              disabled={evaluating}
              onClick={handleRunEvaluation}
            >
              {evaluating
                ? '⏳ AI đang phân tích nhận xét...'
                : '🤖 Mẫu Đánh giá & Đề xuất cải thiện Agents'}
            </button>
          </div>
        </div>

        {excelStats && (
          <div className="quick-stats-bar" style={{ marginBottom: '1rem' }}>
            <div className="stat-card">
              <div className="stat-info">
                <h5>Tổng câu (results.xlsx)</h5>
                <div className="stat-value">{excelStats.total_answers || 0}</div>
              </div>
              <div className="stat-icon">📋</div>
            </div>
            <div className="stat-card emerald">
              <div className="stat-info">
                <h5>Số câu Đúng (Correct)</h5>
                <div className="stat-value">{excelStats.correct || 0}</div>
              </div>
              <div className="stat-icon">✅</div>
            </div>
            <div className="stat-card carrot">
              <div className="stat-info">
                <h5>Số câu Sai (Incorrect)</h5>
                <div className="stat-value">{excelStats.incorrect || 0}</div>
              </div>
              <div className="stat-icon">❌</div>
            </div>
            <div className="stat-card wisteria">
              <div className="stat-info">
                <h5>Hiệu suất (Effort)</h5>
                <div className="stat-value">{excelStats.effort || 0}%</div>
              </div>
              <div className="stat-icon">🎯</div>
            </div>
          </div>
        )}

        {ev && (
          <div
            style={{
              background: 'var(--bg-body)',
              border: '1px solid var(--border-color)',
              borderLeft: '5px solid var(--color-periwinkle)',
              borderRadius: '10px',
              padding: '1.25rem 1.5rem',
              marginTop: '1rem',
            }}
          >
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                flexWrap: 'wrap',
                gap: '0.5rem',
                marginBottom: '0.75rem',
              }}
            >
              <h4 style={{ color: 'var(--color-periwinkle-dark)', margin: 0, fontSize: '1.15rem' }}>
                📝 Mẫu Đánh Giá Theo Nhận Xét: {ev.rating}
              </h4>
              <span className="level-badge" style={{ backgroundColor: 'var(--color-periwinkle)', marginBottom: 0 }}>
                {evalReport.model}
              </span>
            </div>

            <p style={{ marginBottom: '1rem', color: 'var(--text-main)' }}>{ev.overall_comment}</p>

            <div className="flat-grid-2" style={{ marginBottom: '1rem' }}>
              <div className="flat-box">
                <h5>💪 Điểm mạnh ghi nhận</h5>
                <ul style={{ paddingLeft: '1.2rem', margin: 0 }}>
                  {(ev.strengths || []).map((s, idx) => (
                    <li key={idx}>{s}</li>
                  ))}
                </ul>
              </div>
              <div className="flat-box">
                <h5>⚠️ Lỗ hổng cần khắc phục</h5>
                <ul style={{ paddingLeft: '1.2rem', margin: 0 }}>
                  {(ev.weaknesses || []).map((w, idx) => (
                    <li key={idx}>{w}</li>
                  ))}
                </ul>
              </div>
            </div>

            <h5 style={{ color: 'var(--text-main)', marginBottom: '0.6rem' }}>
              🚀 Đề xuất phương pháp cải thiện cho hệ thống AI Agents:
            </h5>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {(ev.agent_improvements || []).map((item, idx) => (
                <div
                  key={idx}
                  style={{
                    background: '#ffffff',
                    border: '1px solid var(--border-color)',
                    borderLeft: '4px solid var(--color-primary)',
                    borderRadius: '8px',
                    padding: '0.75rem 1rem',
                  }}
                >
                  <strong style={{ color: 'var(--color-primary-dark)' }}>{item.agent}:</strong>{' '}
                  <span style={{ color: 'var(--text-main)' }}>{item.proposal}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* LOCALSTORAGE HISTORY TABLE */}
      <div className="history-card">
        <div className="history-header">
          <div>
            <h3 style={{ fontSize: '1.35rem', color: 'var(--text-main)' }}>
              📊 Nhật ký Luyện tập &amp; Đánh giá Năng lực
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Toàn bộ tiến trình làm bài được lưu an toàn trong trình duyệt.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button type="button" className="flat-btn flat-btn-success" onClick={exportAllHistoryCSV}>
              📥 Xuất toàn bộ Lịch sử ra CSV
            </button>
            <button type="button" className="flat-btn flat-btn-danger" onClick={onClearHistory}>
              🗑️ Xóa lịch sử
            </button>
          </div>
        </div>

        {history.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
            <p>Chưa có lịch sử làm bài nào.</p>
            <p style={{ marginTop: '0.5rem' }}>
              Hãy sang tab &ldquo;Luyện tập &amp; Đề thi&rdquo; để thử sức ngay!
            </p>
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table className="flat-table">
              <thead>
                <tr>
                  <th>Thời gian</th>
                  <th>Cấp độ</th>
                  <th>Điểm số</th>
                  <th>Tỷ lệ</th>
                  <th>Đánh giá</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td>{item.date}</td>
                    <td>
                      <span
                        className="level-badge"
                        style={{ backgroundColor: 'var(--color-periwinkle)', marginBottom: 0 }}
                      >
                        {item.level}
                      </span>
                    </td>
                    <td>
                      <strong>
                        {item.score} / {item.total}
                      </strong>
                    </td>
                    <td>
                      <strong>{item.percentage}%</strong>
                    </td>
                    <td>
                      <span
                        style={{
                          fontWeight: 700,
                          color:
                            item.percentage >= 66
                              ? 'var(--color-success)'
                              : 'var(--color-danger)',
                        }}
                      >
                        {item.percentage >= 66 ? '✓ Đạt' : '✗ Cần ôn lại'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
