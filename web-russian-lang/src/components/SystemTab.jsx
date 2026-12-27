import React, { useEffect, useRef, useState } from 'react';

export default function SystemTab({ onShowToast }) {
  const [docsList, setDocsList] = useState([]);
  const [vdbStats, setVdbStats] = useState({});
  const [docsError, setDocsError] = useState(null);

  const [uploadLevel, setUploadLevel] = useState('Tổng hợp');
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const fileRef = useRef(null);

  const [diagReport, setDiagReport] = useState(null);
  const [diagLoading, setDiagLoading] = useState(false);
  const [diagError, setDiagError] = useState(null);

  const loadDocs = async () => {
    setDocsError(null);
    try {
      const resp = await fetch('/api/docs/list');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setDocsList(data.docs || []);
      setVdbStats(data.vector_db || {});
    } catch (err) {
      setDocsError(err.message);
    }
  };

  const runDiagnostics = async (withQuota = false) => {
    setDiagLoading(true);
    setDiagError(null);
    try {
      const resp = withQuota
        ? await fetch('/api/troubleshoot/quota', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: '{}',
          })
        : await fetch('/api/troubleshoot');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setDiagReport(data);
    } catch (err) {
      setDiagError(err.message);
    } finally {
      setDiagLoading(false);
    }
  };

  useEffect(() => {
    loadDocs();
    runDiagnostics(false);
  }, []);

  const handleUpload = async () => {
    const file = fileRef.current?.files?.[0];
    if (!file) {
      onShowToast('Vui lòng chọn file tài liệu (.pdf, .docx, .txt, .md)!');
      return;
    }
    setUploading(true);
    setUploadResult(null);
    try {
      const b64 = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(new Error('Không thể đọc file'));
        reader.readAsDataURL(file);
      });
      const resp = await fetch('/api/docs/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          filename: file.name,
          content_base64: b64,
          level: uploadLevel,
        }),
      });
      const data = await resp.json();
      if (!resp.ok || data.error) throw new Error(data.error || `HTTP ${resp.status}`);
      setUploadResult({ ok: true, data });
      if (fileRef.current) fileRef.current.value = '';
      loadDocs();
      onShowToast('Upload tài liệu & cập nhật Vector DB thành công!');
    } catch (err) {
      setUploadResult({ ok: false, error: err.message });
    } finally {
      setUploading(false);
    }
  };

  const q = diagReport?.quota || {};
  const vdb = diagReport?.vector_db || {};

  return (
    <section className="tab-content active">
      <div className="flat-grid-2" style={{ gap: '1.5rem', alignItems: 'start' }}>
        <div className="lesson-detail-card">
          <div
            style={{
              borderBottom: '1px solid var(--border-color)',
              paddingBottom: '0.75rem',
              marginBottom: '1rem',
            }}
          >
            <h3 style={{ color: 'var(--text-main)' }}>📤 Upload Tài Liệu Học Thuật vào Vector DB</h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
              Tài liệu (<code>.pdf, .docx, .txt, .md</code>, tối đa 20MB) được lưu qua{' '}
              <code>utils/save/docs_save.py</code> vào{' '}
              <code>Ngôn ngữ Nga 🇷🇺/Tai_lieu_hoc_thuat/</code> và nạp ngay vào Vector DB cho AI
              Agent.
            </p>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            <div>
              <label
                htmlFor="docUploadLevel"
                style={{ fontWeight: 700, display: 'block', marginBottom: '0.35rem' }}
              >
                Phân loại trình độ tài liệu:
              </label>
              <select
                id="docUploadLevel"
                className="flat-select"
                style={{ width: '100%' }}
                value={uploadLevel}
                onChange={(e) => setUploadLevel(e.target.value)}
              >
                <option value="Tổng hợp">🌟 Tổng hợp / Tham khảo chung</option>
                <option value="A1">🟢 Trình độ A1</option>
                <option value="A2">🟡 Trình độ A2</option>
                <option value="B1">🔵 Trình độ B1</option>
                <option value="B2-C1">🟣 Trình độ B2 - C1</option>
              </select>
            </div>

            <div>
              <label
                htmlFor="docUploadFile"
                style={{ fontWeight: 700, display: 'block', marginBottom: '0.35rem' }}
              >
                Chọn file tài liệu:
              </label>
              <input
                ref={fileRef}
                type="file"
                id="docUploadFile"
                accept=".pdf,.doc,.docx,.txt,.md"
                className="flat-select"
                style={{ width: '100%', padding: '0.65rem' }}
              />
            </div>

            <button
              type="button"
              className="flat-btn flat-btn-success"
              disabled={uploading}
              onClick={handleUpload}
            >
              {uploading ? '⏳ Đang tải lên & nạp Vector DB...' : '🚀 Tải lên & Nạp vào Vector DB'}
            </button>

            {uploadResult && (
              <div
                className={`feedback-box show ${uploadResult.ok ? 'correct' : 'wrong'}`}
                style={{ marginBottom: 0 }}
              >
                {uploadResult.ok ? (
                  <>
                    <div className="feedback-title">✅ Đã lưu &amp; nạp thành công vào Vector DB!</div>
                    <div className="feedback-explanation">
                      File: <strong>{uploadResult.data.filename}</strong> (
                      {Math.round((uploadResult.data.size_bytes || 0) / 1024)} KB)
                      <br />
                      {uploadResult.data.vector_db?.message} (Tổng Vector DB:{' '}
                      <strong>{uploadResult.data.vector_db?.total_chunks || 0}</strong> chunks /{' '}
                      {uploadResult.data.vector_db?.unique_sources || 0} nguồn).
                    </div>
                  </>
                ) : (
                  <>
                    <div className="feedback-title">❌ Upload thất bại</div>
                    <div className="feedback-explanation">{uploadResult.error}</div>
                  </>
                )}
              </div>
            )}
          </div>

          <div style={{ marginTop: '1.5rem' }}>
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '0.6rem',
              }}
            >
              <h4 style={{ color: 'var(--text-main)', margin: 0 }}>
                📚 Tài liệu học thuật đã tải lên
              </h4>
              <button
                type="button"
                className="flat-btn flat-btn-outline flat-btn-sm"
                onClick={loadDocs}
              >
                🔄 Làm mới
              </button>
            </div>

            {docsError ? (
              <p style={{ color: 'var(--color-danger)' }}>Không tải được danh sách ({docsError}).</p>
            ) : (
              <>
                <div className="flat-note" style={{ margin: '0 0 0.75rem 0' }}>
                  <strong>Vector DB hiện tại:</strong> {vdbStats.total_chunks || 0} chunks từ{' '}
                  {vdbStats.unique_sources || 0} tài liệu.
                </div>
                {docsList.length === 0 ? (
                  <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
                    Chưa có tài liệu nào được upload thêm.
                  </p>
                ) : (
                  <table className="flat-table">
                    <thead>
                      <tr>
                        <th>Tên file</th>
                        <th>Dung lượng</th>
                        <th>Thời gian</th>
                      </tr>
                    </thead>
                    <tbody>
                      {docsList.map((d) => (
                        <tr key={d.filename}>
                          <td>
                            <strong>{d.filename}</strong>
                          </td>
                          <td>{d.size_kb} KB</td>
                          <td>{d.modified_at}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </>
            )}
          </div>
        </div>

        <div className="lesson-detail-card">
          <div
            style={{
              borderBottom: '1px solid var(--border-color)',
              paddingBottom: '0.75rem',
              marginBottom: '1rem',
            }}
          >
            <h3 style={{ color: 'var(--text-main)' }}>
              🩺 Kiểm Tra Hệ Thống &amp; Quota AI (Troubleshoot)
            </h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
              Tích hợp trực tiếp từ <code>utils/troubleshoot/trouble_shoot.py</code> và tự động ghi
              log vào <code>utils/logs/</code>.
            </p>
          </div>

          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
            <button
              type="button"
              className="flat-btn flat-btn-primary"
              disabled={diagLoading}
              onClick={() => runDiagnostics(false)}
            >
              🔍 Kiểm tra Hệ thống &amp; Vector DB
            </button>
            <button
              type="button"
              className="flat-btn flat-btn-success"
              disabled={diagLoading}
              onClick={() => runDiagnostics(true)}
            >
              ⚡ Kiểm tra Quota Nemotron Super
            </button>
          </div>

          {diagLoading ? (
            <p style={{ color: 'var(--text-muted)', fontWeight: 600 }}>
              ⏳ Đang chạy chẩn đoán hệ thống...
            </p>
          ) : diagError ? (
            <div className="feedback-box show wrong">Lỗi kiểm tra hệ thống: {diagError}</div>
          ) : diagReport ? (
            <table className="flat-table">
              <tbody>
                <tr>
                  <td>
                    <strong>Thời gian kiểm tra</strong>
                  </td>
                  <td>{diagReport.timestamp}</td>
                </tr>
                <tr>
                  <td>
                    <strong>Web Server (Port {diagReport.server_port})</strong>
                  </td>
                  <td>
                    {diagReport.port_online ? (
                      <span style={{ color: 'var(--color-success)', fontWeight: 700 }}>
                        ✅ Online
                      </span>
                    ) : (
                      <span style={{ color: 'var(--color-danger)', fontWeight: 700 }}>
                        ❌ Offline
                      </span>
                    )}
                  </td>
                </tr>
                <tr>
                  <td>
                    <strong>AI Agents Import</strong>
                  </td>
                  <td>
                    {diagReport.agents_import_ok ? (
                      <span style={{ color: 'var(--color-success)', fontWeight: 700 }}>
                        ✅ Sẵn sàng
                      </span>
                    ) : (
                      <span style={{ color: 'var(--color-danger)', fontWeight: 700 }}>
                        ❌ Lỗi import
                      </span>
                    )}
                  </td>
                </tr>
                <tr>
                  <td>
                    <strong>Vector DB</strong>
                  </td>
                  <td>
                    {vdb.loaded
                      ? `✅ Đã nạp (${vdb.total_chunks} chunks / ${vdb.unique_sources} tài liệu)`
                      : '❌ Chưa nạp'}
                  </td>
                </tr>
                <tr>
                  <td>
                    <strong>Model Nemotron Super</strong>
                  </td>
                  <td>
                    <code>{q.model || ''}</code>
                    <br />
                    {q.available === true ? (
                      <span style={{ color: 'var(--color-success)', fontWeight: 700 }}>
                        ✅ Còn Quota ({q.latency_ms} ms)
                      </span>
                    ) : q.available === false ? (
                      <span style={{ color: 'var(--color-danger)', fontWeight: 700 }}>
                        ❌ {q.status || 'Lỗi'}: {q.message}
                      </span>
                    ) : (
                      <span style={{ color: 'var(--text-muted)', fontWeight: 700 }}>
                        Chưa kiểm tra
                      </span>
                    )}
                  </td>
                </tr>
                {q.usage && (
                  <tr>
                    <td>
                      <strong>Token Usage (Ping)</strong>
                    </td>
                    <td>
                      Prompt: {q.usage.prompt_tokens || 0}, Completion:{' '}
                      {q.usage.completion_tokens || 0}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          ) : (
            <p style={{ color: 'var(--text-muted)' }}>
              Nhấn một trong hai nút trên để chạy chẩn đoán hệ thống.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}

