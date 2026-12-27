import React from 'react';

export default function StatsBar({ history }) {
  const totalAttempts = history.length;
  const totalAnswered = history.reduce((acc, item) => acc + (item.total || 0), 0);
  const totalCorrect = history.reduce((acc, item) => acc + (item.score || 0), 0);
  const avgAccuracy = totalAnswered > 0 ? Math.round((totalCorrect / totalAnswered) * 100) : 0;

  return (
    <section className="quick-stats-bar">
      <div className="stat-card">
        <div className="stat-info">
          <h5>Số lần làm bài</h5>
          <div className="stat-value">{totalAttempts}</div>
        </div>
        <div className="stat-icon">📝</div>
      </div>
      <div className="stat-card emerald">
        <div className="stat-info">
          <h5>Câu hỏi đã giải</h5>
          <div className="stat-value">{totalAnswered}</div>
        </div>
        <div className="stat-icon">🎯</div>
      </div>
      <div className="stat-card carrot">
        <div className="stat-info">
          <h5>Độ chính xác TB</h5>
          <div className="stat-value">{avgAccuracy}%</div>
        </div>
        <div className="stat-icon">📈</div>
      </div>
      <div className="stat-card wisteria">
        <div className="stat-info">
          <h5>Cấp độ hỗ trợ</h5>
          <div className="stat-value">A1 - C1</div>
        </div>
        <div className="stat-icon">🎓</div>
      </div>
    </section>
  );
}

