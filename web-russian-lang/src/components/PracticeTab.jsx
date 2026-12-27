import React, { useEffect, useRef, useState } from 'react';
import { RUSSIAN_DATA } from '../data/russianData';
import { cleanForCSV, downloadCSV, speakRussianText } from '../utils/csvExport';

const CYRILLIC_KEYS = [
  'а','б','в','г','д','е','ё','ж','з','и','й','к','л','м','н','о','п',
  'р','с','т','у','ф','х','ц','ч','ш','щ','ъ','ы','ь','э','ю','я',
];

const LETTERS = ['A', 'B', 'C', 'D'];

export default function PracticeTab({
  practiceMode,
  onChangePracticeMode,
  quizFilterLevel,
  onChangeQuizFilterLevel,
  onRecordQuizAttempt,
  onGoToRoadmap,
  onShowToast,
}) {
  // --- QUIZ STATE ---
  const [qIndex, setQIndex] = useState(0);
  const [selectedOpt, setSelectedOpt] = useState(null);
  const [checked, setChecked] = useState(false);
  const [userAnswers, setUserAnswers] = useState([]);
  const [quizScore, setQuizScore] = useState(0);
  const [quizCompleted, setQuizCompleted] = useState(false);

  // --- WRITING PRACTICE STATE ---
  const [writingLevel, setWritingLevel] = useState('all');
  const [writingPrompt, setWritingPrompt] = useState(null);
  const [showHint, setShowHint] = useState(false);
  const [writingInput, setWritingInput] = useState('');
  const [writingChecking, setWritingChecking] = useState(false);
  const [writingResult, setWritingResult] = useState(null);
  const [writingHistory, setWritingHistory] = useState([]);
  const textareaRef = useRef(null);

  // --- DATA/ EXCEL QUIZ STATE ---
  const [dataQuizQuestions, setDataQuizQuestions] = useState([]);
  const [dataSheetsCount, setDataSheetsCount] = useState(0);

  // --- SHORT ANSWERS STATE ---
  const [shortAnswersList, setShortAnswersList] = useState([]);
  const [saIndex, setSaIndex] = useState(0);
  const [saInput, setSaInput] = useState('');
  const [saChecked, setSaChecked] = useState(false);
  const [saCheckResult, setSaCheckResult] = useState(null);
  const [saScore, setSaScore] = useState(0);
  const [saAnswersLog, setSaAnswersLog] = useState([]);
  const [saCompleted, setSaCompleted] = useState(false);
  const [saManageOpen, setSaManageOpen] = useState(false);
  const [saNewContext, setSaNewContext] = useState('');
  const [saNewAnswer, setSaNewAnswer] = useState('');
  const [saEditingId, setSaEditingId] = useState(null);
  const saInputRef = useRef(null);

  const loadDataQuiz = async () => {
    try {
      const resp = await fetch('/api/exc/quiz');
      if (!resp.ok) return;
      const data = await resp.json();
      setDataQuizQuestions(data.questions || []);
      setDataSheetsCount((data.sheets || []).length);
    } catch {
      // ignore if offline
    }
  };

  const loadShortAnswers = async () => {
    try {
      const resp = await fetch('/api/short-answers/list');
      if (!resp.ok) return;
      const data = await resp.json();
      setShortAnswersList(data.data || []);
    } catch {
      // ignore if offline
    }
  };

  useEffect(() => {
    loadDataQuiz();
    loadShortAnswers();
  }, []);

  const allCombinedQuestions = [...RUSSIAN_DATA.exercises, ...dataQuizQuestions];
  const questions =
    quizFilterLevel === 'all'
      ? allCombinedQuestions
      : quizFilterLevel === 'DATA'
      ? dataQuizQuestions
      : RUSSIAN_DATA.exercises.filter(
          (q) => q.level.toUpperCase() === quizFilterLevel.toUpperCase()
        );

  const restartQuiz = (newLevel = quizFilterLevel) => {
    if (newLevel !== quizFilterLevel) onChangeQuizFilterLevel(newLevel);
    setQIndex(0);
    setSelectedOpt(null);
    setChecked(false);
    setUserAnswers([]);
    setQuizScore(0);
    setQuizCompleted(false);
  };

  useEffect(() => {
    setQIndex(0);
    setSelectedOpt(null);
    setChecked(false);
    setUserAnswers([]);
    setQuizScore(0);
    setQuizCompleted(false);
  }, [quizFilterLevel]);

  const loadRandomPrompt = async (lvl = writingLevel) => {
    setShowHint(false);
    setWritingInput('');
    setWritingResult(null);
    try {
      const resp = await fetch('/api/practice/random', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          level: lvl,
          exclude_id: writingPrompt?.id || '',
        }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      setWritingPrompt(data);
    } catch {
      setWritingPrompt({
        id: 'WP_LOCAL_01',
        level: 'A1',
        topic: 'Cách 6 - Nơi chốn',
        vietnamese: 'Bây giờ bạn của tôi đang sống và học tập ở Mát-xcơ-va.',
        reference_russian: 'Сейчас мой друг живёт и учится в Москве.',
        grammar_focus: 'Chia động từ жить (живёт), учиться (учится) và Cách 6 (в Москве).',
        hints: 'Сейчас / мой друг / жить / в Москве',
      });
    }
  };

  useEffect(() => {
    if (practiceMode === 'writing' && !writingPrompt) {
      loadRandomPrompt(writingLevel);
    }
  }, [practiceMode]);

  const handleCheckAnswer = () => {
    if (selectedOpt === null || !questions[qIndex]) return;
    const q = questions[qIndex];
    const isCorrect = selectedOpt === q.correctAnswer;
    const nextScore = isCorrect ? quizScore + 1 : quizScore;
    setQuizScore(nextScore);
    setChecked(true);
    setUserAnswers((prev) => [
      ...prev,
      {
        questionId: q.id,
        level: q.level,
        topic: q.topic,
        question: q.question,
        selectedOptionText: q.options[selectedOpt],
        correctOptionText: q.options[q.correctAnswer],
        isCorrect,
        explanation: q.explanation,
      },
    ]);
  };

  const handleNextQuestion = () => {
    if (qIndex < questions.length - 1) {
      setQIndex(qIndex + 1);
      setSelectedOpt(null);
      setChecked(false);
    } else {
      setQuizCompleted(true);
      const total = questions.length;
      const percent = total > 0 ? Math.round((quizScore / total) * 100) : 0;
      onRecordQuizAttempt({
        id: 'ATT_' + Date.now(),
        date: new Date().toLocaleString('vi-VN'),
        level: quizFilterLevel === 'all' ? 'Tổng hợp' : quizFilterLevel,
        score: quizScore,
        total,
        percentage: percent,
        details: userAnswers,
      });

      // Đồng bộ lưu kết quả vào data/results.xlsx thông qua utils/tools/quiz_queue.py
      const itemsToSave = userAnswers.map((ans) => ({
        exc_id: String(ans.questionId).replace(/^DATA_[^_]+_/, ''),
        answers: ans.selectedOptionText,
        status: ans.isCorrect ? 'Correct' : 'Incorrect',
      }));
      fetch('/api/analytics/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: itemsToSave, append: true }),
      }).catch(() => {});

      onShowToast('Đã hoàn thành bài tập & lưu vào data/results.xlsx!');
    }
  };

  const exportQuizCSV = () => {
    if (userAnswers.length === 0) {
      alert('Chưa có dữ liệu bài làm để xuất CSV!');
      return;
    }
    const headers = [
      'Mã câu hỏi',
      'Cấp độ',
      'Chủ đề ngữ pháp',
      'Nội dung câu hỏi',
      'Câu trả lời của bạn',
      'Đáp án chính xác',
      'Kết quả',
      'Điểm',
      'Giải thích ngữ pháp',
    ];
    const rows = userAnswers.map((ans) => [
      ans.questionId,
      ans.level,
      ans.topic,
      cleanForCSV(ans.question),
      cleanForCSV(ans.selectedOptionText),
      cleanForCSV(ans.correctOptionText),
      ans.isCorrect ? 'ĐÚNG' : 'SAI',
      ans.isCorrect ? 1 : 0,
      cleanForCSV(ans.explanation),
    ]);
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
    const fileName = `Ket_qua_tieng_Nga_${quizFilterLevel}_${timestamp}.csv`;
    downloadCSV(headers, rows, fileName);
    onShowToast(`📥 Đã xuất file CSV thành công: ${fileName}`);
  };

  const insertCyrillic = (ch) => {
    const el = textareaRef.current;
    if (!el) {
      setWritingInput((prev) => prev + ch);
      return;
    }
    const start = el.selectionStart ?? writingInput.length;
    const end = el.selectionEnd ?? writingInput.length;
    const next = writingInput.slice(0, start) + ch + writingInput.slice(end);
    setWritingInput(next);
    setTimeout(() => {
      el.focus();
      el.selectionStart = el.selectionEnd = start + ch.length;
    }, 0);
  };

  const checkWriting = async () => {
    if (!writingPrompt) {
      onShowToast('Vui lòng bấm Random câu tiếng Việt trước!');
      return;
    }
    const usr = writingInput.trim();
    if (!usr) {
      onShowToast('Vui lòng nhập bản dịch tiếng Nga của bạn!');
      return;
    }
    setWritingChecking(true);
    setWritingResult(null);
    try {
      const resp = await fetch('/api/practice/check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          vietnamese: writingPrompt.vietnamese,
          user_russian: usr,
          level: writingPrompt.level,
          reference_russian: writingPrompt.reference_russian || '',
        }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const res = await resp.json();
      setWritingResult(res);
      setWritingHistory((prev) => [
        {
          time: new Date().toLocaleString('vi-VN'),
          level: writingPrompt.level,
          topic: writingPrompt.topic,
          vietnamese: writingPrompt.vietnamese,
          user_russian: usr,
          corrected_russian: res.corrected_russian || '',
          score: res.score ?? 0,
          is_correct: res.is_correct ? 'ĐẠT' : 'CẦN SỬA',
          errors_summary: (res.errors || [])
            .map((e) => `[${e.error_type}] ${e.wrong_part} -> ${e.correction}`)
            .join(' | '),
          feedback: res.feedback || '',
        },
        ...prev,
      ]);
    } catch (err) {
      setWritingResult({ error: err.message });
    } finally {
      setWritingChecking(false);
    }
  };

  const exportWritingCSV = () => {
    if (writingHistory.length === 0) {
      alert('Chưa có lịch sử luyện dịch văn bản nào để xuất CSV!');
      return;
    }
    const headers = [
      'Thời gian',
      'Cấp độ',
      'Chủ đề',
      'Câu tiếng Việt mẫu',
      'Bản dịch của bạn',
      'Câu chuẩn đề xuất',
      'Điểm (0-100)',
      'Đánh giá',
      'Chi tiết lỗi ngữ pháp',
      'Nhận xét',
    ];
    const rows = writingHistory.map((item) => [
      item.time,
      item.level,
      item.topic,
      cleanForCSV(item.vietnamese),
      cleanForCSV(item.user_russian),
      cleanForCSV(item.corrected_russian),
      item.score,
      item.is_correct,
      cleanForCSV(item.errors_summary),
      cleanForCSV(item.feedback),
    ]);
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
    const fileName = `Luyen_dich_tieng_Nga_${timestamp}.csv`;
    downloadCSV(headers, rows, fileName);
    onShowToast(`📥 Đã xuất file CSV thành công: ${fileName}`);
  };

  // --- SHORT ANSWERS HANDLERS ---
  const restartShortAnswers = () => {
    setSaIndex(0);
    setSaInput('');
    setSaChecked(false);
    setSaCheckResult(null);
    setSaScore(0);
    setSaAnswersLog([]);
    setSaCompleted(false);
  };

  const insertShortAnswerCyrillic = (ch) => {
    const el = saInputRef.current;
    if (!el) {
      setSaInput((prev) => prev + ch);
      return;
    }
    const start = el.selectionStart ?? saInput.length;
    const end = el.selectionEnd ?? saInput.length;
    const next = saInput.slice(0, start) + ch + saInput.slice(end);
    setSaInput(next);
    setTimeout(() => {
      el.focus();
      el.selectionStart = el.selectionEnd = start + ch.length;
    }, 0);
  };

  const handleCheckShortAnswer = async () => {
    const currentSA = shortAnswersList[saIndex];
    if (!currentSA) return;
    const userAns = saInput.trim();
    if (!userAns) {
      onShowToast('Vui lòng nhập câu trả lời ngắn của bạn!');
      return;
    }

    let result;
    try {
      const resp = await fetch('/api/short-answers/check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          exc_id: currentSA.exc_id,
          user_answer: userAns,
          expected_answer: currentSA.answers,
        }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      result = await resp.json();
    } catch {
      const norm = (s) =>
        String(s || '')
          .trim()
          .toLowerCase()
          .replace(/[.!?,;:«»"'()]+/g, '')
          .replace(/\s+/g, ' ');
      const candidates = String(currentSA.answers || '')
        .split(/\s*(?:\||\/)\s*/)
        .map(norm)
        .filter(Boolean);
      const isCorrect = candidates.includes(norm(userAns));
      result = {
        is_correct: isCorrect,
        user_answer: userAns,
        expected_answer: currentSA.answers,
        message: isCorrect ? 'Chính xác!' : `Chưa chính xác. Đáp án chuẩn: ${currentSA.answers}`,
      };
    }

    const nextScore = result.is_correct ? saScore + 1 : saScore;
    setSaScore(nextScore);
    setSaCheckResult(result);
    setSaChecked(true);
    setSaAnswersLog((prev) => [
      ...prev,
      {
        exc_id: currentSA.exc_id,
        context: currentSA.context,
        userAnswer: userAns,
        expectedAnswer: currentSA.answers,
        isCorrect: Boolean(result.is_correct),
      },
    ]);
  };

  const handleNextShortAnswer = () => {
    if (saIndex < shortAnswersList.length - 1) {
      setSaIndex(saIndex + 1);
      setSaInput('');
      setSaChecked(false);
      setSaCheckResult(null);
    } else {
      setSaCompleted(true);
      const total = shortAnswersList.length;
      const percent = total > 0 ? Math.round((saScore / total) * 100) : 0;
      onRecordQuizAttempt({
        id: 'SA_' + Date.now(),
        date: new Date().toLocaleString('vi-VN'),
        level: 'Trả lời ngắn',
        score: saScore,
        total,
        percentage: percent,
        details: saAnswersLog.map((item) => ({
          questionId: `SHORT_${item.exc_id}`,
          level: 'SHORT',
          topic: 'Câu trả lời ngắn',
          question: item.context,
          selectedOptionText: item.userAnswer,
          correctOptionText: item.expectedAnswer,
          isCorrect: item.isCorrect,
          explanation: `Đáp án chuẩn: ${item.expectedAnswer}`,
        })),
      });

      const itemsToSave = saAnswersLog.map((item) => ({
        exc_id: `SHORT_${item.exc_id}`,
        answers: item.userAnswer,
        status: item.isCorrect ? 'Correct' : 'Incorrect',
      }));
      fetch('/api/analytics/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: itemsToSave, append: true }),
      }).catch(() => {});

      onShowToast('Đã hoàn thành bài tập Câu trả lời ngắn & lưu vào data/results.xlsx!');
    }
  };

  const exportShortAnswerCSV = () => {
    if (saAnswersLog.length === 0) {
      alert('Chưa có dữ liệu bài làm Câu trả lời ngắn để xuất CSV!');
      return;
    }
    const headers = [
      'Mã câu hỏi',
      'Ngữ cảnh / Câu hỏi',
      'Câu trả lời của bạn',
      'Đáp án chuẩn',
      'Kết quả',
      'Điểm',
    ];
    const rows = saAnswersLog.map((item) => [
      item.exc_id,
      cleanForCSV(item.context),
      cleanForCSV(item.userAnswer),
      cleanForCSV(item.expectedAnswer),
      item.isCorrect ? 'ĐÚNG' : 'SAI',
      item.isCorrect ? 1 : 0,
    ]);
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
    const fileName = `Cau_tra_loi_ngan_${timestamp}.csv`;
    downloadCSV(headers, rows, fileName);
    onShowToast(`📥 Đã xuất file CSV thành công: ${fileName}`);
  };

  const handleSeedShortAnswers = async () => {
    try {
      const resp = await fetch('/api/short-answers/seed', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ overwrite: false }),
      });
      const data = await resp.json();
      setShortAnswersList(data.data || []);
      restartShortAnswers();
      onShowToast(data.message || 'Đã nạp bộ câu hỏi mẫu!');
    } catch (err) {
      onShowToast(`Lỗi nạp câu hỏi mẫu: ${err.message}`);
    }
  };

  const handleSaveShortAnswerItem = async () => {
    if (!saNewContext.trim() || !saNewAnswer.trim()) {
      onShowToast('Vui lòng nhập đầy đủ câu hỏi và đáp án chuẩn!');
      return;
    }
    try {
      const isEdit = saEditingId !== null;
      const endpoint = isEdit ? '/api/short-answers/update' : '/api/short-answers/add';
      const payload = isEdit
        ? { exc_id: saEditingId, context: saNewContext.trim(), answers: saNewAnswer.trim() }
        : { context: saNewContext.trim(), answers: saNewAnswer.trim() };
      const resp = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (data.data) setShortAnswersList(data.data);
      setSaNewContext('');
      setSaNewAnswer('');
      setSaEditingId(null);
      onShowToast(data.message || 'Đã lưu câu hỏi ngắn!');
    } catch (err) {
      onShowToast(`Lỗi lưu câu hỏi: ${err.message}`);
    }
  };

  const handleDeleteShortAnswerItem = async (id) => {
    if (!window.confirm(`Xóa câu hỏi ngắn ID #${id}?`)) return;
    try {
      const resp = await fetch('/api/short-answers/remove', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ exc_id: id }),
      });
      const data = await resp.json();
      if (data.data) setShortAnswersList(data.data);
      restartShortAnswers();
      onShowToast(data.message || `Đã xóa câu hỏi ID #${id}`);
    } catch (err) {
      onShowToast(`Lỗi xóa câu hỏi: ${err.message}`);
    }
  };

  const currentQ = questions[qIndex];
  const progressPercent = questions.length > 0 ? Math.round(((qIndex + 1) / questions.length) * 100) : 0;
  const finalPercent = questions.length > 0 ? Math.round((quizScore / questions.length) * 100) : 0;

  const currentSA = shortAnswersList[saIndex];
  const saProgressPercent =
    shortAnswersList.length > 0 ? Math.round(((saIndex + 1) / shortAnswersList.length) * 100) : 0;
  const saFinalPercent =
    shortAnswersList.length > 0 ? Math.round((saScore / shortAnswersList.length) * 100) : 0;

  return (
    <section className="tab-content active">
      <div className="practice-mode-switcher">
        <button
          type="button"
          className={`practice-mode-btn ${practiceMode === 'quiz' ? 'active' : ''}`}
          onClick={() => onChangePracticeMode('quiz')}
        >
          📝 Trắc nghiệm ngữ pháp (Quiz)
        </button>
        <button
          type="button"
          className={`practice-mode-btn ${practiceMode === 'short_answer' ? 'active' : ''}`}
          onClick={() => onChangePracticeMode('short_answer')}
        >
          💬 Câu trả lời ngắn ({shortAnswersList.length})
        </button>
        <button
          type="button"
          className={`practice-mode-btn ${practiceMode === 'writing' ? 'active' : ''}`}
          onClick={() => onChangePracticeMode('writing')}
        >
          ✍️ Luyện dịch &amp; Sửa lỗi văn bản (AI Agent)
        </button>
      </div>

      {practiceMode === 'quiz' ? (
        <div>
          <div className="csv-export-banner">
            <div className="csv-export-info">
              <h4>📥 Tính năng Xuất kết quả bài làm ra CSV</h4>
              <p>
                Tải kết quả làm bài dạng bảng chuẩn UTF-8 (mở tốt trên Excel và Google Sheets) để
                lưu nhật ký học tập cá nhân.
              </p>
            </div>
            <button type="button" className="flat-btn flat-btn-success" onClick={exportQuizCSV}>
              📊 Xuất kết quả CSV hiện tại
            </button>
          </div>

          <div className="quiz-controls-bar">
            <div className="filter-group">
              <label htmlFor="quizFilterSelect" style={{ fontWeight: 700, color: 'var(--text-main)' }}>
                Lọc theo cấp độ:
              </label>
              <select
                id="quizFilterSelect"
                className="flat-select"
                value={quizFilterLevel}
                onChange={(e) => restartQuiz(e.target.value)}
              >
                <option value="all">🌟 Tất cả các cấp độ ({allCombinedQuestions.length} câu)</option>
                <option value="A1">🟢 Cấp độ A1 (Căn bản)</option>
                <option value="A2">🟡 Cấp độ A2 (Sơ cấp)</option>
                <option value="B1">🔵 Cấp độ B1 (Trung cấp)</option>
                <option value="B2-C1">🟣 Cấp độ B2 - C1 (Nâng cao)</option>
                <option value="DATA">
                  📂 Bộ đề từ thư mục data/ ({dataQuizQuestions.length} câu • {dataSheetsCount} file)
                </option>
              </select>
            </div>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              <button
                type="button"
                className="flat-btn flat-btn-outline flat-btn-sm"
                onClick={() => {
                  loadDataQuiz();
                  onShowToast('Đã đồng bộ lại bộ đề trắc nghiệm từ data/!');
                }}
              >
                📂 Đồng bộ data/
              </button>
              <button type="button" className="flat-btn flat-btn-outline" onClick={() => restartQuiz()}>
                🔄 Làm mới bài tập
              </button>
            </div>
          </div>

          {!quizCompleted && currentQ && (
            <div className="quiz-card">
              <div className="quiz-progress-wrapper">
                <div className="quiz-progress-text">
                  <span>
                    Câu {qIndex + 1} / {questions.length}
                  </span>
                  <span>Chủ đề: {currentQ.topic}</span>
                </div>
                <div className="quiz-progress-bar">
                  <div className="quiz-progress-fill" style={{ width: `${progressPercent}%` }} />
                </div>
              </div>

              <div className="question-header">
                <span className="level-badge" style={{ backgroundColor: 'var(--color-periwinkle)' }}>
                  {currentQ.level}
                </span>
              </div>

              <div
                className="question-text"
                dangerouslySetInnerHTML={{ __html: currentQ.question }}
              />

              <div className="options-container">
                {currentQ.options.map((opt, idx) => {
                  let cls = 'quiz-option-btn';
                  if (!checked && selectedOpt === idx) cls += ' selected';
                  if (checked) {
                    if (idx === currentQ.correctAnswer) cls += ' correct';
                    else if (idx === selectedOpt) cls += ' wrong';
                  }
                  return (
                    <button
                      key={idx}
                      type="button"
                      className={cls}
                      onClick={() => !checked && setSelectedOpt(idx)}
                    >
                      <span className="option-marker">{LETTERS[idx]}</span>
                      <span>{opt}</span>
                    </button>
                  );
                })}
              </div>

              {checked && (
                <div
                  className={`feedback-box show ${
                    selectedOpt === currentQ.correctAnswer ? 'correct' : 'wrong'
                  }`}
                >
                  <div className="feedback-title">
                    {selectedOpt === currentQ.correctAnswer
                      ? '✅ Chính xác! Tuyệt vời!'
                      : '❌ Chưa chính xác!'}
                  </div>
                  <div className="feedback-explanation">
                    <strong>Giải thích:</strong> {currentQ.explanation}
                  </div>
                </div>
              )}

              <div className="quiz-action-bar">
                <button
                  type="button"
                  className="flat-btn flat-btn-outline"
                  onClick={() => restartQuiz()}
                >
                  Bỏ qua bài này
                </button>
                {!checked ? (
                  <button
                    type="button"
                    className="flat-btn flat-btn-primary"
                    disabled={selectedOpt === null}
                    onClick={handleCheckAnswer}
                  >
                    Kiểm tra đáp án
                  </button>
                ) : (
                  <button
                    type="button"
                    className="flat-btn flat-btn-success"
                    onClick={handleNextQuestion}
                  >
                    {qIndex === questions.length - 1 ? 'Hoàn thành bài tập' : 'Câu tiếp theo ➔'}
                  </button>
                )}
              </div>
            </div>
          )}

          {quizCompleted && (
            <div className="quiz-summary-card show">
              <h2 style={{ fontSize: '1.75rem', color: 'var(--text-main)' }}>
                🎉 Hoàn Thành Bài Luyện Tập!
              </h2>
              <p style={{ color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                Dưới đây là kết quả đánh giá năng lực của bạn:
              </p>

              <div className="summary-score-circle">
                <div className="score-num">
                  {quizScore}/{questions.length}
                </div>
                <div className="score-total">{finalPercent}%</div>
              </div>

              <div
                style={{
                  fontSize: '1.2rem',
                  fontWeight: 700,
                  margin: '1rem 0',
                  color:
                    finalPercent >= 85
                      ? 'var(--color-success)'
                      : finalPercent >= 66
                      ? 'var(--color-periwinkle-dark)'
                      : 'var(--color-accent)',
                }}
              >
                {finalPercent >= 85
                  ? '🏆 Xuất sắc! Nắm vững kiến thức!'
                  : finalPercent >= 66
                  ? '🎉 Đạt yêu cầu chuẩn TRKI!'
                  : '💪 Cần ôn tập thêm bài học tương ứng!'}
              </div>

              <div className="summary-actions">
                <button
                  type="button"
                  className="flat-btn flat-btn-primary"
                  onClick={() => restartQuiz()}
                >
                  🔄 Làm lại bài kiểm tra
                </button>
                <button
                  type="button"
                  className="flat-btn flat-btn-success"
                  onClick={exportQuizCSV}
                >
                  📥 Xuất kết quả chi tiết ra file CSV
                </button>
                <button
                  type="button"
                  className="flat-btn flat-btn-outline"
                  onClick={onGoToRoadmap}
                >
                  📚 Quay về trang Lộ trình
                </button>
              </div>
            </div>
          )}
        </div>
      ) : practiceMode === 'short_answer' ? (
        <div>
          <div className="csv-export-banner">
            <div className="csv-export-info">
              <h4>💬 Bài Tập Câu Trả Lời Ngắn (<code>data/short_answers.xlsx</code>)</h4>
              <p>
                Luyện điền từ, chia động từ và dịch câu ngắn tiếng Nga. Dữ liệu đồng bộ trực tiếp
                với <code>utils/tools/short_answers.py</code>.
              </p>
            </div>
            <button type="button" className="flat-btn flat-btn-success" onClick={exportShortAnswerCSV}>
              📥 Xuất kết quả CSV
            </button>
          </div>

          <div className="quiz-controls-bar">
            <div className="filter-group">
              <span style={{ fontWeight: 700, color: 'var(--text-main)' }}>
                Tổng số câu hỏi: {shortAnswersList.length} câu
              </span>
            </div>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              <button
                type="button"
                className="flat-btn flat-btn-outline flat-btn-sm"
                onClick={() => setSaManageOpen((prev) => !prev)}
              >
                {saManageOpen ? '✖ Đóng quản lý' : '➕ Thêm / Quản lý câu hỏi'}
              </button>
              <button
                type="button"
                className="flat-btn flat-btn-outline flat-btn-sm"
                onClick={() => {
                  loadShortAnswers();
                  onShowToast('Đã đồng bộ lại data/short_answers.xlsx!');
                }}
              >
                📂 Đồng bộ Excel
              </button>
              <button
                type="button"
                className="flat-btn flat-btn-outline"
                onClick={restartShortAnswers}
              >
                🔄 Làm lại từ đầu
              </button>
            </div>
          </div>

          {saManageOpen && (
            <div className="quiz-card" style={{ marginBottom: '1.25rem' }}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '0.5rem',
                  marginBottom: '1rem',
                }}
              >
                <h4 style={{ margin: 0, color: 'var(--text-main)' }}>
                  {saEditingId !== null
                    ? `✏️ Chỉnh sửa câu hỏi #${saEditingId}`
                    : '➕ Thêm câu trả lời ngắn mới vào Excel'}
                </h4>
                <button
                  type="button"
                  className="flat-btn flat-btn-outline flat-btn-sm"
                  onClick={handleSeedShortAnswers}
                >
                  🌱 Nạp bộ câu hỏi mẫu
                </button>
              </div>

              <div style={{ display: 'grid', gap: '0.75rem' }}>
                <div>
                  <label
                    htmlFor="saNewContextInput"
                    style={{ display: 'block', fontWeight: 700, marginBottom: '0.3rem' }}
                  >
                    Ngữ cảnh / Câu hỏi (<code>context</code>):
                  </label>
                  <input
                    id="saNewContextInput"
                    type="text"
                    className="writing-textarea"
                    style={{ minHeight: 'auto', padding: '0.6rem 0.85rem' }}
                    value={saNewContext}
                    onChange={(e) => setSaNewContext(e.target.value)}
                    placeholder="Ví dụ: Điền dạng đúng của 'Москва' ở Cách 6: Я живу в ..."
                  />
                </div>
                <div>
                  <label
                    htmlFor="saNewAnswerInput"
                    style={{ display: 'block', fontWeight: 700, marginBottom: '0.3rem' }}
                  >
                    Đáp án chuẩn (<code>answers</code>, ngăn cách nhiều đáp án đúng bằng dấu{' '}
                    <code>|</code>):
                  </label>
                  <input
                    id="saNewAnswerInput"
                    type="text"
                    className="writing-textarea"
                    style={{ minHeight: 'auto', padding: '0.6rem 0.85rem' }}
                    value={saNewAnswer}
                    onChange={(e) => setSaNewAnswer(e.target.value)}
                    placeholder="Ví dụ: Москве"
                  />
                </div>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button
                    type="button"
                    className="flat-btn flat-btn-primary"
                    onClick={handleSaveShortAnswerItem}
                  >
                    {saEditingId !== null ? '💾 Lưu thay đổi' : '➕ Thêm vào Excel'}
                  </button>
                  {saEditingId !== null && (
                    <button
                      type="button"
                      className="flat-btn flat-btn-outline"
                      onClick={() => {
                        setSaEditingId(null);
                        setSaNewContext('');
                        setSaNewAnswer('');
                      }}
                    >
                      Hủy sửa
                    </button>
                  )}
                </div>
              </div>

              {shortAnswersList.length > 0 && (
                <div style={{ marginTop: '1.25rem', overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
                    <thead>
                      <tr style={{ borderBottom: '2px solid var(--border-color)', textAlign: 'left' }}>
                        <th style={{ padding: '0.5rem' }}>ID</th>
                        <th style={{ padding: '0.5rem' }}>Câu hỏi / Ngữ cảnh</th>
                        <th style={{ padding: '0.5rem' }}>Đáp án</th>
                        <th style={{ padding: '0.5rem' }}>Thao tác</th>
                      </tr>
                    </thead>
                    <tbody>
                      {shortAnswersList.map((item) => (
                        <tr key={item.exc_id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                          <td style={{ padding: '0.5rem', fontWeight: 700 }}>#{item.exc_id}</td>
                          <td style={{ padding: '0.5rem' }}>{item.context}</td>
                          <td style={{ padding: '0.5rem', fontWeight: 600 }}>{item.answers}</td>
                          <td style={{ padding: '0.5rem', whiteSpace: 'nowrap' }}>
                            <button
                              type="button"
                              className="flat-btn flat-btn-outline flat-btn-sm"
                              style={{ marginRight: '0.35rem' }}
                              onClick={() => {
                                setSaEditingId(item.exc_id);
                                setSaNewContext(item.context);
                                setSaNewAnswer(item.answers);
                              }}
                            >
                              ✏️
                            </button>
                            <button
                              type="button"
                              className="flat-btn flat-btn-outline flat-btn-sm"
                              onClick={() => handleDeleteShortAnswerItem(item.exc_id)}
                            >
                              🗑️
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {shortAnswersList.length === 0 ? (
            <div className="quiz-card" style={{ textAlign: 'center', padding: '2.25rem 1.5rem' }}>
              <h3 style={{ color: 'var(--text-main)', marginBottom: '0.5rem' }}>
                📭 Chưa có câu hỏi nào trong <code>data/short_answers.xlsx</code>
              </h3>
              <p style={{ color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
                Bạn có thể nạp ngay 8 câu hỏi tiếng Nga mẫu hoặc tự thêm câu hỏi mới.
              </p>
              <div style={{ display: 'flex', justifyContent: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="flat-btn flat-btn-primary"
                  onClick={handleSeedShortAnswers}
                >
                  🌱 Nạp 8 câu hỏi mẫu ngay
                </button>
                <button
                  type="button"
                  className="flat-btn flat-btn-outline"
                  onClick={() => setSaManageOpen(true)}
                >
                  ➕ Tự thêm câu hỏi mới
                </button>
              </div>
            </div>
          ) : !saCompleted && currentSA ? (
            <div className="quiz-card">
              <div className="quiz-progress-wrapper">
                <div className="quiz-progress-text">
                  <span>
                    Câu {saIndex + 1} / {shortAnswersList.length}
                  </span>
                  <span>Mã bài tập: #{currentSA.exc_id}</span>
                </div>
                <div className="quiz-progress-bar">
                  <div className="quiz-progress-fill" style={{ width: `${saProgressPercent}%` }} />
                </div>
              </div>

              <div className="question-header">
                <span className="level-badge" style={{ backgroundColor: 'var(--color-periwinkle)' }}>
                  TRẢ LỜI NGẮN
                </span>
              </div>

              <div className="question-text">{currentSA.context}</div>

              <div style={{ marginTop: '1rem' }}>
                <label
                  htmlFor="shortAnswerInput"
                  style={{ display: 'block', fontWeight: 700, marginBottom: '0.4rem', color: 'var(--text-main)' }}
                >
                  Nhập câu trả lời của bạn:
                </label>
                <input
                  id="shortAnswerInput"
                  ref={saInputRef}
                  type="text"
                  className="writing-textarea"
                  style={{ minHeight: 'auto', padding: '0.75rem 1rem', fontSize: '1.05rem' }}
                  disabled={saChecked}
                  value={saInput}
                  onChange={(e) => setSaInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !saChecked) {
                      e.preventDefault();
                      handleCheckShortAnswer();
                    }
                  }}
                  placeholder="Nhập từ hoặc cụm từ tiếng Nga..."
                />

                {!saChecked && (
                  <div className="cyrillic-kbd-wrapper">
                    <span
                      style={{
                        fontSize: '0.8rem',
                        color: 'var(--text-muted)',
                        fontWeight: 600,
                        marginRight: '0.4rem',
                      }}
                    >
                      Bàn phím Nga nhanh:
                    </span>
                    <div className="cyrillic-kbd">
                      {CYRILLIC_KEYS.map((ch) => (
                        <button
                          key={ch}
                          type="button"
                          className="cyr-key"
                          onClick={() => insertShortAnswerCyrillic(ch)}
                        >
                          {ch}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {saChecked && saCheckResult && (
                <div
                  className={`feedback-box show ${
                    saCheckResult.is_correct ? 'correct' : 'wrong'
                  }`}
                >
                  <div className="feedback-title">
                    {saCheckResult.is_correct
                      ? '✅ Chính xác! Tuyệt vời!'
                      : '❌ Chưa chính xác!'}
                  </div>
                  <div
                    className="feedback-explanation"
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '0.5rem',
                    }}
                  >
                    <span>
                      <strong>Đáp án chuẩn:</strong> {saCheckResult.expected_answer}
                    </span>
                    <button
                      type="button"
                      className="flat-btn flat-btn-success flat-btn-sm"
                      onClick={() =>
                        speakRussianText(
                          String(saCheckResult.expected_answer || '').split('|')[0].trim(),
                          0.88
                        )
                      }
                    >
                      🔊 Nghe phát âm
                    </button>
                  </div>
                </div>
              )}

              <div className="quiz-action-bar">
                <button
                  type="button"
                  className="flat-btn flat-btn-outline"
                  onClick={restartShortAnswers}
                >
                  Làm lại từ đầu
                </button>
                {!saChecked ? (
                  <button
                    type="button"
                    className="flat-btn flat-btn-primary"
                    disabled={!saInput.trim()}
                    onClick={handleCheckShortAnswer}
                  >
                    Kiểm tra đáp án
                  </button>
                ) : (
                  <button
                    type="button"
                    className="flat-btn flat-btn-success"
                    onClick={handleNextShortAnswer}
                  >
                    {saIndex === shortAnswersList.length - 1
                      ? 'Hoàn thành bài tập'
                      : 'Câu tiếp theo ➔'}
                  </button>
                )}
              </div>
            </div>
          ) : (
            <div className="quiz-summary-card show">
              <h2 style={{ fontSize: '1.75rem', color: 'var(--text-main)' }}>
                🎉 Hoàn Thành Bài Tập Câu Trả Lời Ngắn!
              </h2>
              <p style={{ color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                Kết quả luyện tập của bạn đã được lưu lại:
              </p>

              <div className="summary-score-circle">
                <div className="score-num">
                  {saScore}/{shortAnswersList.length}
                </div>
                <div className="score-total">{saFinalPercent}%</div>
              </div>

              <div className="summary-actions">
                <button
                  type="button"
                  className="flat-btn flat-btn-primary"
                  onClick={restartShortAnswers}
                >
                  🔄 Làm lại bài tập
                </button>
                <button
                  type="button"
                  className="flat-btn flat-btn-success"
                  onClick={exportShortAnswerCSV}
                >
                  📥 Xuất kết quả CSV
                </button>
                <button
                  type="button"
                  className="flat-btn flat-btn-outline"
                  onClick={onGoToRoadmap}
                >
                  📚 Quay về trang Lộ trình
                </button>
              </div>
            </div>
          )}
        </div>
      ) : (
        <div>
          <div className="csv-export-banner">
            <div className="csv-export-info">
              <h4>✍️ Agent Luyện Văn Bản Tiếng Nga (Dịch Việt ➔ Nga &amp; Chấm Lỗi Ngữ Pháp)</h4>
              <p>
                Hệ thống lấy ngẫu nhiên câu tiếng Việt mẫu theo trình độ, bạn tự dịch sang tiếng Nga
                và AI Agent sẽ soi từng lỗi Cách, Giống, Thể động từ.
              </p>
            </div>
            <button type="button" className="flat-btn flat-btn-success" onClick={exportWritingCSV}>
              📥 Xuất kết quả luyện dịch CSV
            </button>
          </div>

          <div className="quiz-controls-bar">
            <div className="filter-group">
              <label
                htmlFor="writingLevelSelect"
                style={{ fontWeight: 700, color: 'var(--text-main)' }}
              >
                Trình độ câu mẫu:
              </label>
              <select
                id="writingLevelSelect"
                className="flat-select"
                value={writingLevel}
                onChange={(e) => {
                  setWritingLevel(e.target.value);
                  loadRandomPrompt(e.target.value);
                }}
              >
                <option value="all">🌟 Tất cả cấp độ (A1 - C1)</option>
                <option value="A1">🟢 Cấp độ A1 (Căn bản)</option>
                <option value="A2">🟡 Cấp độ A2 (Sơ cấp)</option>
                <option value="B1">🔵 Cấp độ B1 (Trung cấp)</option>
                <option value="B2-C1">🟣 Cấp độ B2 - C1 (Cao cấp)</option>
              </select>
            </div>
            <button
              type="button"
              className="flat-btn flat-btn-primary"
              onClick={() => loadRandomPrompt(writingLevel)}
            >
              🎲 Random câu tiếng Việt mới
            </button>
          </div>

          <div className="quiz-card">
            <div className="question-header" style={{ justifyContent: 'space-between', flexWrap: 'wrap' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <span className="level-badge" style={{ backgroundColor: 'var(--color-periwinkle)' }}>
                  {writingPrompt?.level || 'A1'}
                </span>
                <span style={{ fontWeight: 700, color: 'var(--text-muted)' }}>
                  Chủ đề: {writingPrompt?.topic || 'Đang tải...'}
                </span>
              </div>
              <button
                type="button"
                className="flat-btn flat-btn-outline flat-btn-sm"
                onClick={() => setShowHint(!showHint)}
              >
                💡 {showHint ? 'Ẩn gợi ý' : 'Xem gợi ý ngữ pháp'}
              </button>
            </div>

            <div className="writing-prompt-box">
              <div
                style={{
                  fontSize: '0.82rem',
                  textTransform: 'uppercase',
                  color: 'var(--text-muted)',
                  fontWeight: 700,
                  marginBottom: '0.35rem',
                }}
              >
                Hãy dịch câu sau sang tiếng Nga:
              </div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-main)' }}>
                {writingPrompt?.vietnamese || 'Đang tải câu mẫu...'}
              </div>
              {showHint && writingPrompt && (
                <div className="flat-note" style={{ marginTop: '0.9rem', marginBottom: 0 }}>
                  <strong>Trọng tâm ngữ pháp:</strong> {writingPrompt.grammar_focus}
                  <br />
                  <strong>Gợi ý từ khóa:</strong> <code>{writingPrompt.hints}</code>
                </div>
              )}
            </div>

            <div style={{ marginTop: '1.25rem' }}>
              <label
                htmlFor="writingRuInput"
                style={{ display: 'block', fontWeight: 700, marginBottom: '0.4rem', color: 'var(--text-main)' }}
              >
                Bản dịch tiếng Nga của bạn:
              </label>
              <textarea
                id="writingRuInput"
                ref={textareaRef}
                className="writing-textarea"
                rows={3}
                value={writingInput}
                onChange={(e) => setWritingInput(e.target.value)}
                placeholder="Nhập câu tiếng Nga của bạn tại đây (ví dụ: Сейчас мой друг живёт в Москве.)..."
              />

              <div className="cyrillic-kbd-wrapper">
                <span
                  style={{
                    fontSize: '0.8rem',
                    color: 'var(--text-muted)',
                    fontWeight: 600,
                    marginRight: '0.4rem',
                  }}
                >
                  Bàn phím Nga nhanh:
                </span>
                <div className="cyrillic-kbd">
                  {CYRILLIC_KEYS.map((ch) => (
                    <button
                      key={ch}
                      type="button"
                      className="cyr-key"
                      onClick={() => insertCyrillic(ch)}
                    >
                      {ch}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="quiz-action-bar" style={{ marginTop: '1.25rem' }}>
              <button
                type="button"
                className="flat-btn flat-btn-outline"
                onClick={() => {
                  setWritingInput('');
                  setWritingResult(null);
                }}
              >
                🧹 Xóa ô nhập
              </button>
              <button
                type="button"
                className="flat-btn flat-btn-success"
                disabled={writingChecking}
                onClick={checkWriting}
              >
                {writingChecking
                  ? '⏳ AI Agent đang chấm lỗi ngữ pháp...'
                  : '🔍 Kiểm tra lỗi ngữ pháp (AI Agent)'}
              </button>
            </div>
          </div>

          {writingResult && (
            <div className="quiz-card">
              {writingResult.error ? (
                <div className="feedback-box show wrong">
                  Không thể kết nối tới Agent API ({writingResult.error}).
                </div>
              ) : (
                <>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '1rem',
                      borderBottom: '1px solid var(--border-color)',
                      paddingBottom: '1rem',
                      marginBottom: '1rem',
                    }}
                  >
                    <div>
                      <h3 style={{ color: 'var(--text-main)', marginBottom: '0.25rem' }}>
                        📊 Kết quả chấm bài của AI Agent
                      </h3>
                      <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
                        {writingResult.feedback}
                      </p>
                    </div>
                    <div
                      style={{
                        background:
                          (writingResult.score ?? 0) >= 85
                            ? 'var(--color-success)'
                            : (writingResult.score ?? 0) >= 60
                            ? 'var(--color-accent)'
                            : 'var(--color-danger)',
                        color: '#ffffff',
                        padding: '0.6rem 1.1rem',
                        borderRadius: '8px',
                        fontSize: '1.25rem',
                        fontWeight: 800,
                      }}
                    >
                      {writingResult.score ?? 0} / 100 điểm
                    </div>
                  </div>

                  <div
                    style={{
                      background: 'var(--color-success-light)',
                      borderLeft: '5px solid var(--color-success)',
                      padding: '0.9rem 1rem',
                      borderRadius: '8px',
                      marginBottom: '1.25rem',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '0.75rem',
                    }}
                  >
                    <div>
                      <div
                        style={{
                          fontSize: '0.8rem',
                          fontWeight: 700,
                          color: '#145a32',
                          textTransform: 'uppercase',
                        }}
                      >
                        Câu tiếng Nga chuẩn đề xuất:
                      </div>
                      <div style={{ fontSize: '1.12rem', fontWeight: 700, color: '#145a32' }}>
                        {writingResult.corrected_russian}
                      </div>
                    </div>
                    <button
                      type="button"
                      className="flat-btn flat-btn-success flat-btn-sm"
                      onClick={() => speakRussianText(writingResult.corrected_russian, 0.88)}
                    >
                      🔊 Nghe phát âm
                    </button>
                  </div>

                  <h4 style={{ color: 'var(--text-main)', marginBottom: '0.6rem' }}>
                    🔍 Chi tiết kiểm tra lỗi ngữ pháp:
                  </h4>
                  {writingResult.errors && writingResult.errors.length > 0 ? (
                    writingResult.errors.map((err, idx) => (
                      <div key={idx} className="writing-error-item">
                        <span className="writing-error-type">
                          {err.error_type || 'Lỗi ngữ pháp'}
                        </span>
                        <div style={{ fontSize: '0.98rem', marginBottom: '0.25rem' }}>
                          <span
                            style={{
                              textDecoration: 'line-through',
                              color: '#c0392b',
                              fontWeight: 700,
                            }}
                          >
                            {err.wrong_part}
                          </span>
                          &nbsp;➔&nbsp;
                          <span style={{ color: '#1e8449', fontWeight: 700 }}>
                            {err.correction}
                          </span>
                        </div>
                        <div style={{ fontSize: '0.9rem', color: '#475569' }}>
                          {err.explanation}
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="feedback-box show correct">
                      <div className="feedback-title">
                        ✅ Tuyệt vời! Không phát hiện lỗi ngữ pháp nào.
                      </div>
                    </div>
                  )}

                  {writingResult.alternative_translations &&
                    writingResult.alternative_translations.length > 0 && (
                      <div style={{ marginTop: '1rem' }}>
                        <strong>Cách diễn đạt tự nhiên khác:</strong>
                        <ul style={{ paddingLeft: '1.25rem', marginTop: '0.35rem' }}>
                          {writingResult.alternative_translations.map((alt, idx) => (
                            <li key={idx}>
                              <em>{alt}</em>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                  {writingResult.sources && writingResult.sources.length > 0 && (
                    <div
                      style={{
                        marginTop: '1rem',
                        fontSize: '0.84rem',
                        color: 'var(--text-muted)',
                      }}
                    >
                      <strong>📚 Tài liệu tham chiếu (Vector DB):</strong>{' '}
                      {writingResult.sources.map((s, idx) => (
                        <span
                          key={idx}
                          style={{
                            display: 'inline-block',
                            background: 'var(--bg-muted)',
                            padding: '2px 6px',
                            borderRadius: '4px',
                            margin: '2px',
                          }}
                        >
                          {s.source} (tr.{s.page})
                        </span>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}

