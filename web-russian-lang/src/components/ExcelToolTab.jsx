import React, { useEffect, useRef, useState } from 'react';
import { cleanForCSV, downloadCSV } from '../utils/csvExport';

export default function ExcelToolTab({ onShowToast }) {
  const [sheets, setSheets] = useState([]);
  const [activeSheet, setActiveSheet] = useState('exercises.xlsx');
  const [newSheetName, setNewSheetName] = useState('');
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(false);

  // Form state matching upload_exc.py (exc_id, exercise, result [4 options], answers)
  const [excId, setExcId] = useState(1);
  const [exercise, setExercise] = useState('');
  const [opt1, setOpt1] = useState('');
  const [opt2, setOpt2] = useState('');
  const [opt3, setOpt3] = useState('');
  const [opt4, setOpt4] = useState('');
  const [answers, setAnswers] = useState('');
  const [editingId, setEditingId] = useState(null);
  const [statusMsg, setStatusMsg] = useState(null);
  const fileRef = useRef(null);

  const loadSheetsList = async () => {
    try {
      const resp = await fetch('/api/exc/sheets');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setSheets(data.sheets || []);
    } catch (err) {
      setStatusMsg({ ok: false, text: `Lỗi tải danh sách sheet: ${err.message}` });
    }
  };

  const loadSheetData = async (sheetName = activeSheet) => {
    setLoading(true);
    try {
      const resp = await fetch(`/api/exc/read?sheet=${encodeURIComponent(sheetName)}`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const loadedRows = data.data || [];
      setRows(loadedRows);
      if (loadedRows.length > 0) {
        const maxId = Math.max(...loadedRows.map((r) => Number(r.exc_id) || 0));
        setExcId(maxId + 1);
      } else {
        setExcId(1);
      }
    } catch (err) {
      setStatusMsg({ ok: false, text: `Lỗi đọc sheet: ${err.message}` });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSheetsList();
    loadSheetData(activeSheet);
  }, []);

  const handleSelectSheet = (name) => {
    setActiveSheet(name);
    setEditingId(null);
    resetForm();
    loadSheetData(name);
  };

  const buildFrame = () => {
    const opts = [opt1, opt2, opt3, opt4].map((o) => o.trim()).filter(Boolean);
    return {
      exc_id: Number(excId) || 1,
      exercise: exercise.trim(),
      result: opts.join(', '),
      answers: answers.trim(),
    };
  };

  const resetForm = (nextId = null) => {
    setEditingId(null);
    setExercise('');
    setOpt1('');
    setOpt2('');
    setOpt3('');
    setOpt4('');
    setAnswers('');
    if (nextId !== null) setExcId(nextId);
  };

  const handleAction = async (endpoint, payload, successToast) => {
    setStatusMsg(null);
    try {
      const resp = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const res = await resp.json();
      if (!resp.ok || (res.message && res.message.startsWith('System Error'))) {
        throw new Error(res.message || res.error || `HTTP ${resp.status}`);
      }
      const nextRows = res.data || [];
      setRows(nextRows);
      const maxId = nextRows.length > 0 ? Math.max(...nextRows.map((r) => Number(r.exc_id) || 0)) : 0;
      resetForm(maxId + 1);
      loadSheetsList();
      setStatusMsg({ ok: true, text: res.message || successToast });
      onShowToast(successToast);
    } catch (err) {
      setStatusMsg({ ok: false, text: err.message });
    }
  };

  const handleGenerate = () => {
    if (!exercise.trim()) {
      onShowToast('Vui lòng nhập nội dung bài tập (exercise)!');
      return;
    }
    const targetSheet = (newSheetName.trim() || activeSheet).trim();
    const finalName = targetSheet.toLowerCase().endsWith('.xlsx') ? targetSheet : `${targetSheet}.xlsx`;
    setActiveSheet(finalName);
    setNewSheetName('');
    handleAction(
      '/api/exc/generate',
      { sheet_name: finalName, frame: buildFrame() },
      `Đã tạo/ghi đè sheet ${finalName}`
    );
  };

  const handleAddRow = () => {
    if (!exercise.trim()) {
      onShowToast('Vui lòng nhập nội dung bài tập (exercise)!');
      return;
    }
    handleAction(
      '/api/exc/add',
      { sheet_name: activeSheet, frame: buildFrame() },
      'Đã thêm bài tập mới vào Excel!'
    );
  };

  const handleUpdateRow = () => {
    if (editingId === null) return;
    handleAction(
      '/api/exc/update',
      { sheet_name: activeSheet, exc_id: editingId, frame: buildFrame() },
      `Đã cập nhật bài tập ID #${editingId}!`
    );
  };

  const handleRemoveRow = (id) => {
    if (!window.confirm(`Xóa bài tập exc_id = ${id} khỏi ${activeSheet}?`)) return;
    handleAction(
      '/api/exc/remove',
      { sheet_name: activeSheet, exc_id: id },
      `Đã xóa bài tập ID #${id}!`
    );
  };

  const startEditRow = (row) => {
    setEditingId(Number(row.exc_id));
    setExcId(Number(row.exc_id));
    setExercise(String(row.exercise || ''));
    const parts = String(row.result || '')
      .split(',')
      .map((s) => s.trim());
    setOpt1(parts[0] || '');
    setOpt2(parts[1] || '');
    setOpt3(parts[2] || '');
    setOpt4(parts[3] || '');
    setAnswers(String(row.answers || ''));
  };

  const handleUploadExcelFile = async () => {
    const file = fileRef.current?.files?.[0];
    if (!file) {
      onShowToast('Vui lòng chọn file .xlsx để tải lên!');
      return;
    }
    try {
      const b64 = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(new Error('Không đọc được file'));
        reader.readAsDataURL(file);
      });
      const resp = await fetch('/api/exc/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: file.name, content_base64: b64 }),
      });
      const data = await resp.json();
      if (!resp.ok || (data.message && data.message.startsWith('System Error'))) {
        throw new Error(data.message || data.error || `HTTP ${resp.status}`);
      }
      setActiveSheet(data.sheet_name || file.name);
      setRows(data.data || []);
      if (fileRef.current) fileRef.current.value = '';
      loadSheetsList();
      onShowToast(`Đã nạp file ${data.sheet_name || file.name}!`);
    } catch (err) {
      setStatusMsg({ ok: false, text: err.message });
    }
  };

  const handleExportCSV = () => {
    if (rows.length === 0) {
      onShowToast('Sheet hiện tại chưa có dữ liệu để xuất CSV!');
      return;
    }
    const headers = ['exc_id', 'exercise', 'result', 'answers'];
    const csvRows = rows.map((r) => [
      r.exc_id,
      cleanForCSV(r.exercise),
      cleanForCSV(r.result),
      cleanForCSV(r.answers),
    ]);
    const fileName = `${activeSheet.replace(/\.xlsx$/i, '')}_export.csv`;
    downloadCSV(headers, csvRows, fileName);
    onShowToast(`📥 Đã xuất CSV: ${fileName}`);
  };

  return (
    <section className="tab-content active">
      <div className="csv-export-banner">
        <div className="csv-export-info">
          <h4>📊 GUI Quản Lý Bài Tập Excel (<code>utils/tools/upload_exc.py</code>)</h4>
          <p>
            Tạo mới, thêm dòng, cập nhật, xóa và tải lên bảng bài tập <code>.xlsx</code> trong thư
            mục <code>data/</code> trực quan không cần dùng dòng lệnh.
          </p>
        </div>
        <button type="button" className="flat-btn flat-btn-success" onClick={handleExportCSV}>
          📥 Xuất bảng hiện tại ra CSV
        </button>
      </div>

      {/* Sheet Selector & Upload Bar */}
      <div className="quiz-controls-bar" style={{ gap: '1rem' }}>
        <div className="filter-group" style={{ flexWrap: 'wrap' }}>
          <label htmlFor="excSheetSelect" style={{ fontWeight: 700, color: 'var(--text-main)' }}>
            File Excel (<code>data/</code>):
          </label>
          <select
            id="excSheetSelect"
            className="flat-select"
            value={activeSheet}
            onChange={(e) => handleSelectSheet(e.target.value)}
          >
            {sheets.length === 0 && <option value="exercises.xlsx">exercises.xlsx (chưa tạo)</option>}
            {sheets.map((s) => (
              <option key={s.name} value={s.name}>
                {s.name} ({s.rows} dòng • {s.size_kb} KB)
              </option>
            ))}
          </select>
          <input
            type="text"
            className="flat-select"
            style={{ minWidth: '190px', fontWeight: 500 }}
            placeholder="Tên sheet mới (vd: a1_quiz.xlsx)"
            value={newSheetName}
            onChange={(e) => setNewSheetName(e.target.value)}
          />
        </div>

        <div className="filter-group" style={{ flexWrap: 'wrap' }}>
          <input
            ref={fileRef}
            type="file"
            accept=".xlsx"
            className="flat-select"
            style={{ padding: '0.4rem 0.6rem', fontSize: '0.84rem' }}
          />
          <button
            type="button"
            className="flat-btn flat-btn-outline flat-btn-sm"
            onClick={handleUploadExcelFile}
          >
            📤 Tải lên .xlsx
          </button>
          <button
            type="button"
            className="flat-btn flat-btn-outline flat-btn-sm"
            onClick={() => loadSheetData(activeSheet)}
          >
            🔄 Làm mới
          </button>
        </div>
      </div>

      <div className="flat-grid-2" style={{ gap: '1.5rem', alignItems: 'start' }}>
        {/* Left: Form Editor */}
        <div className="lesson-detail-card">
          <div
            style={{
              borderBottom: '1px solid var(--border-color)',
              paddingBottom: '0.75rem',
              marginBottom: '1rem',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <h3 style={{ color: 'var(--text-main)' }}>
              {editingId !== null ? `✏️ Đang sửa bài tập #${editingId}` : '➕ Nhập Bài Tập Mới'}
            </h3>
            <span className="level-badge" style={{ backgroundColor: 'var(--color-periwinkle)', marginBottom: 0 }}>
              {activeSheet}
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            <div>
              <label style={{ fontWeight: 700, display: 'block', marginBottom: '0.25rem' }}>
                Mã bài tập (<code>exc_id</code>):
              </label>
              <input
                type="number"
                className="flat-select"
                style={{ width: '100%' }}
                value={excId}
                disabled={editingId !== null}
                onChange={(e) => setExcId(e.target.value)}
              />
            </div>

            <div>
              <label style={{ fontWeight: 700, display: 'block', marginBottom: '0.25rem' }}>
                Nội dung câu hỏi / bài tập (<code>exercise</code>):
              </label>
              <textarea
                rows={2}
                className="writing-textarea"
                placeholder="Ví dụ: Điền dạng đúng: Я живу в (Москва) ____."
                value={exercise}
                onChange={(e) => setExercise(e.target.value)}
              />
            </div>

            <div>
              <label style={{ fontWeight: 700, display: 'block', marginBottom: '0.35rem' }}>
                4 Lựa chọn kết quả (<code>result</code>):
              </label>
              <div className="flat-grid-2" style={{ margin: 0, gap: '0.5rem' }}>
                <input
                  type="text"
                  className="flat-select"
                  placeholder="Lựa chọn 1 (result 1)"
                  value={opt1}
                  onChange={(e) => setOpt1(e.target.value)}
                />
                <input
                  type="text"
                  className="flat-select"
                  placeholder="Lựa chọn 2 (result 2)"
                  value={opt2}
                  onChange={(e) => setOpt2(e.target.value)}
                />
                <input
                  type="text"
                  className="flat-select"
                  placeholder="Lựa chọn 3 (result 3)"
                  value={opt3}
                  onChange={(e) => setOpt3(e.target.value)}
                />
                <input
                  type="text"
                  className="flat-select"
                  placeholder="Lựa chọn 4 (result 4)"
                  value={opt4}
                  onChange={(e) => setOpt4(e.target.value)}
                />
              </div>
            </div>

            <div>
              <label style={{ fontWeight: 700, display: 'block', marginBottom: '0.25rem' }}>
                Đáp án đúng (<code>answers</code>):
              </label>
              <input
                type="text"
                className="flat-select"
                style={{ width: '100%' }}
                placeholder="Ví dụ: Москве"
                value={answers}
                onChange={(e) => setAnswers(e.target.value)}
              />
            </div>

            <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', marginTop: '0.4rem' }}>
              {editingId !== null ? (
                <button type="button" className="flat-btn flat-btn-success" onClick={handleUpdateRow}>
                  💾 Lưu cập nhật (update_data)
                </button>
              ) : (
                <button type="button" className="flat-btn flat-btn-success" onClick={handleAddRow}>
                  ➕ Thêm dòng (add_sheet)
                </button>
              )}
              <button type="button" className="flat-btn flat-btn-primary" onClick={handleGenerate}>
                🆕 Tạo / Ghi đè Sheet (generate_sheet)
              </button>
              <button
                type="button"
                className="flat-btn flat-btn-outline"
                onClick={() => {
                  const maxId =
                    rows.length > 0 ? Math.max(...rows.map((r) => Number(r.exc_id) || 0)) : 0;
                  resetForm(maxId + 1);
                }}
              >
                🧹 Hủy / Làm mới
              </button>
            </div>

            {statusMsg && (
              <div
                className={`feedback-box show ${statusMsg.ok ? 'correct' : 'wrong'}`}
                style={{ marginBottom: 0 }}
              >
                <div className="feedback-explanation">{statusMsg.text}</div>
              </div>
            )}
          </div>
        </div>

        {/* Right: Data Table */}
        <div className="lesson-detail-card" style={{ overflowX: 'auto' }}>
          <div
            style={{
              borderBottom: '1px solid var(--border-color)',
              paddingBottom: '0.75rem',
              marginBottom: '1rem',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <h3 style={{ color: 'var(--text-main)' }}>📋 Dữ liệu trong {activeSheet}</h3>
            <span style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-muted)' }}>
              {rows.length} bài tập
            </span>
          </div>

          {loading ? (
            <p style={{ color: 'var(--text-muted)' }}>⏳ Đang đọc dữ liệu Excel...</p>
          ) : rows.length === 0 ? (
            <p style={{ color: 'var(--text-muted)' }}>
              Chưa có dữ liệu trong sheet này. Hãy nhập ở form bên trái và bấm{' '}
              <strong>➕ Thêm dòng</strong> hoặc <strong>🆕 Tạo Sheet</strong>!
            </p>
          ) : (
            <table className="flat-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Bài tập (exercise)</th>
                  <th>Lựa chọn (result)</th>
                  <th>Đáp án (answers)</th>
                  <th>Thao tác</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={row.exc_id}>
                    <td>
                      <strong>#{row.exc_id}</strong>
                    </td>
                    <td>{row.exercise}</td>
                    <td style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>{row.result}</td>
                    <td>
                      <strong style={{ color: 'var(--color-success)' }}>{row.answers}</strong>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '0.35rem' }}>
                        <button
                          type="button"
                          className="flat-btn flat-btn-outline flat-btn-sm"
                          onClick={() => startEditRow(row)}
                          title="Sửa"
                        >
                          ✏️
                        </button>
                        <button
                          type="button"
                          className="flat-btn flat-btn-danger flat-btn-sm"
                          onClick={() => handleRemoveRow(row.exc_id)}
                          title="Xóa"
                        >
                          🗑️
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </section>
  );
}

