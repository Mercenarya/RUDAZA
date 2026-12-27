import React, { useEffect, useState } from 'react';
import { RUSSIAN_DATA } from './data/russianData';
import Navbar from './components/Navbar';
import StatsBar from './components/StatsBar';
import RoadmapTab from './components/RoadmapTab';
import PracticeTab from './components/PracticeTab';
import FlashcardsTab from './components/FlashcardsTab';
import GrammarTab from './components/GrammarTab';
import HistoryTab from './components/HistoryTab';
import ExcelToolTab from './components/ExcelToolTab';
import SystemTab from './components/SystemTab';
import FloatingBot from './components/FloatingBot';
import AuthorFooter from './components/AuthorFooter';

const HISTORY_KEY = 'russian_learning_history';

export default function App() {
  const [activeTab, setActiveTab] = useState('roadmap');
  const [currentLevelId, setCurrentLevelId] = useState('a1');
  const [currentLessonId, setCurrentLessonId] = useState('a1_1');

  const [practiceMode, setPracticeMode] = useState('quiz');
  const [quizFilterLevel, setQuizFilterLevel] = useState('all');

  const [history, setHistory] = useState(() => {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  });

  const [botOpen, setBotOpen] = useState(false);
  const [pendingBotQuery, setPendingBotQuery] = useState('');
  const [toastMsg, setToastMsg] = useState('');

  useEffect(() => {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
    } catch {
      // ignore storage quota errors
    }
  }, [history]);

  const showToast = (msg) => {
    setToastMsg(msg);
    setTimeout(() => {
      setToastMsg((prev) => (prev === msg ? '' : prev));
    }, 3400);
  };

  const handleSelectLevel = (levelId, explicitLessonId = null) => {
    setCurrentLevelId(levelId);
    const lvl = RUSSIAN_DATA.levels.find((l) => l.id === levelId);
    if (!lvl) return;
    if (explicitLessonId) {
      setCurrentLessonId(explicitLessonId);
    } else if (!lvl.lessons.some((l) => l.id === currentLessonId)) {
      setCurrentLessonId(lvl.lessons[0].id);
    }
  };

  const handleStartQuiz = (levelCode) => {
    setQuizFilterLevel(levelCode || 'all');
    setPracticeMode('quiz');
    setActiveTab('practice');
  };

  const handleOpenWritingPractice = () => {
    setPracticeMode('writing');
    setActiveTab('practice');
  };

  const handleOpenBotWithQuery = (query) => {
    setBotOpen(true);
    if (query) setPendingBotQuery(query);
  };

  const handleRecordQuizAttempt = (attempt) => {
    setHistory((prev) => [attempt, ...prev]);
  };

  const handleClearHistory = () => {
    if (window.confirm('Bạn có chắc chắn muốn xóa toàn bộ lịch sử luyện tập không?')) {
      setHistory([]);
      showToast('Đã xóa sạch lịch sử học tập.');
    }
  };

  return (
    <>
      <Navbar
        activeTab={activeTab}
        onSwitchTab={setActiveTab}
        onOpenWritingPractice={handleOpenWritingPractice}
        onToggleBot={() => setBotOpen((prev) => !prev)}
      />

      <main className="main-wrapper">
        <StatsBar history={history} />

        {activeTab === 'roadmap' && (
          <RoadmapTab
            currentLevelId={currentLevelId}
            currentLessonId={currentLessonId}
            onSelectLevel={handleSelectLevel}
            onSelectLesson={setCurrentLessonId}
            onStartQuiz={handleStartQuiz}
            onOpenWritingPractice={handleOpenWritingPractice}
            onOpenBotWithQuery={handleOpenBotWithQuery}
            onShowToast={showToast}
          />
        )}

        {activeTab === 'practice' && (
          <PracticeTab
            practiceMode={practiceMode}
            onChangePracticeMode={setPracticeMode}
            quizFilterLevel={quizFilterLevel}
            onChangeQuizFilterLevel={setQuizFilterLevel}
            onRecordQuizAttempt={handleRecordQuizAttempt}
            onGoToRoadmap={() => setActiveTab('roadmap')}
            onShowToast={showToast}
          />
        )}

        {activeTab === 'flashcards' && <FlashcardsTab />}
        {activeTab === 'grammar' && <GrammarTab />}

        {activeTab === 'history' && (
          <HistoryTab
            history={history}
            onClearHistory={handleClearHistory}
            onShowToast={showToast}
          />
        )}

        {activeTab === 'excel' && <ExcelToolTab onShowToast={showToast} />}

        {activeTab === 'system' && <SystemTab onShowToast={showToast} />}
      </main>

      <AuthorFooter />

      <FloatingBot
        isOpen={botOpen}
        onToggle={() => setBotOpen((prev) => !prev)}
        pendingQuery={pendingBotQuery}
        onClearPendingQuery={() => setPendingBotQuery('')}
      />

      {toastMsg && <div className="flat-toast show">{toastMsg}</div>}
    </>
  );
}

