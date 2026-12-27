import React from 'react';
import { RUSSIAN_DATA } from '../data/russianData';

export default function GrammarTab() {
  const { nounDeclension, verbPrefixes } = RUSSIAN_DATA.grammarTables;

  return (
    <section className="tab-content active">
      <div className="lesson-detail-card" style={{ marginBottom: '2rem', overflowX: 'auto' }}>
        <h3 style={{ color: 'var(--text-main)', marginBottom: '0.75rem' }}>{nounDeclension.title}</h3>
        <table className="flat-table">
          <thead>
            <tr>
              {nounDeclension.columns.map((col) => (
                <th key={col}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {nounDeclension.rows.map((r, idx) => (
              <tr key={idx}>
                <td>
                  <strong>{r[0]}</strong>
                </td>
                <td>
                  <em>{r[1]}</em>
                </td>
                <td>{r[2]}</td>
                <td>{r[3]}</td>
                <td>{r[4]}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="lesson-detail-card" style={{ overflowX: 'auto' }}>
        <h3 style={{ color: 'var(--text-main)', marginBottom: '0.75rem' }}>{verbPrefixes.title}</h3>
        <table className="flat-table">
          <thead>
            <tr>
              {verbPrefixes.columns.map((col) => (
                <th key={col}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {verbPrefixes.rows.map((r, idx) => (
              <tr key={idx}>
                <td>
                  <strong style={{ color: 'var(--color-primary-dark)', fontSize: '1.05rem' }}>
                    {r[0]}
                  </strong>
                </td>
                <td>{r[1]}</td>
                <td>
                  <strong>{r[2]}</strong>
                </td>
                <td>
                  <strong>{r[3]}</strong>
                </td>
                <td>
                  <em>{r[4]}</em>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

