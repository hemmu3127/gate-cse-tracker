import { useEffect, useId, useRef, useState } from 'react';
import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Activity, ArrowDownToLine, BookOpen, CalendarDays, Check, CheckCircle2, ChevronLeft, ChevronRight, ClipboardList, Clock3, FileText, Flame, GraduationCap, LayoutDashboard, Link2, Maximize, Pause, Pencil, Play, Plus, RotateCcw, Search, Shield, Sparkles, Target, Trash2, TrendingUp, Trophy, X } from 'lucide-react';

const toISODate = (date) => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
const today = () => toISODate(new Date());
const SUBJECTS = ['Aptitude Maths', 'Engineering Maths', 'Discrete Maths', 'DBMS', 'OS', 'CN', 'DS', 'Algorithms', 'C Programming', 'Digital Logic', 'COA', 'TOC', 'Compiler Design'];
const topicSuggestions = (topics, subject) => topics.filter((item) => !subject || item.subject === subject).map((item) => item.topic);
const blanks = {
  log: () => ({ date: today(), subject: '', topic: '', hours: '', pyqsAttempted: '', pyqsCorrect: '', difficulty: 'Medium', sessionType: 'Study' }),
  mock: () => ({ date: today(), subject: '', topic: '', score: '', accuracy: '', timeTaken: '', weakSubjects: '', sillyMistakes: '', correctAnswers: '', marksObtained: '', wrongAnswers: '', marksLost: '', questionsSkipped: '', timeOfCompletion: '' }),
  practice: () => ({ date: today(), testType: 'DPP', seriesName: '', testName: '', subject: '', topic: '', score: '', maxScore: '', timeTaken: '', notes: '' }),
  dpp: () => ({ dppName: '', seriesName: '', subject: 'Mixed / Full Syllabus', topic: '', dueDate: today(), notes: '' }),
  event: () => ({ eventDate: today(), sessionType: 'Study', subject: '', topic: '', hours: '', startTime: '', endTime: '', priority: '2', note: '', linkUrl: '' }),
  deadline: () => ({ subject: '', topic: '', startDate: '', deadline: today(), notes: '' }),
  note: () => ({ subject: '', topic: '', notes: '', youtubeLinks: '', resourceLinks: '' }),
  mockSchedule: () => ({ name: '', eventDate: today(), subject: 'Full syllabus', startTime: '09:00', endTime: '12:00', durationMinutes: '180', notes: '' }),
};
const navItems = [
  ['dashboard', 'Overview', LayoutDashboard], ['focus', 'Focus sessions', Clock3], ['logs', 'Daily entry', ClipboardList],
  ['insights', 'Study insights', Activity], ['topic-analysis', 'Topic analysis', Target], ['search', 'Global search', Search],
  ['tests', 'DPP & tests', Target], ['planner', 'Calendar & planner', CalendarDays],
  ['notes', 'Notes & resources', BookOpen], ['reports', 'Reports & weak areas', TrendingUp],
];
async function api(url, options = {}) {
  const token = localStorage.getItem('gate_tracker_token');
  const headers = {
    ...(options.body ? { 'Content-Type': 'application/json' } : {}),
    ...(options.headers || {}),
  };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(url, { ...options, headers });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try { message = (await response.json()).message || message; } catch {}
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}
const send = (url, method, body) => api(url, { method, body: JSON.stringify(body) });
const getStoredSession = () => {
  try {
    const raw = localStorage.getItem('gate_tracker_session');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
};
const saveSession = (session) => localStorage.setItem('gate_tracker_session', JSON.stringify(session));
const saveToken = (token) => localStorage.setItem('gate_tracker_token', token);
const clearSession = () => {
  localStorage.removeItem('gate_tracker_session');
  localStorage.removeItem('gate_tracker_token');
};
const fmt = (value, digits = 1) => Number(value || 0).toFixed(digits).replace(/\.0$/, '');
const shortDate = (value) => value ? new Date(`${value}T12:00:00`).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '—';
const formatTime = (value) => {
  if (!value) return '';
  const [hours, minutes] = value.split(':').map(Number);
  return `${hours % 12 || 12}:${String(minutes).padStart(2, '0')} ${hours >= 12 ? 'PM' : 'AM'}`;
};
const scrollToForm = (selector) => window.setTimeout(() => document.querySelector(selector)?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0);
const titles = { dashboard: 'Study command center', focus: 'Focus sessions', logs: 'Daily entry & deadlines', insights: 'Study insights & subjects', 'topic-analysis': 'Individual topic analysis', search: 'Search your workspace', tests: 'Tests & DPP tracker', planner: 'Calendar & planner', notes: 'Notes & resources', reports: 'Reports & weak areas' };

function AuthScreen({ form, setForm, mode, setMode, submitting, onSubmit, error }) {
  const isLogin = mode === 'login';
  return <div style={{ minHeight: '100vh', display: 'grid', placeItems: 'center', background: 'linear-gradient(135deg, #f6f4ff 0%, #eef8ff 100%)', padding: '24px' }}>
    <div style={{ width: '100%', maxWidth: '960px', display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', background: '#fff', borderRadius: '24px', boxShadow: '0 24px 70px rgba(53, 64, 118, 0.12)', border: '1px solid #eceef4', overflow: 'hidden' }}>
      <div style={{ padding: '48px 40px', background: 'linear-gradient(160deg, #2a1f73, #5f5adf 48%, #7dd3fc 100%)', color: '#fff', position: 'relative' }}>
        <div style={{ fontSize: '12px', letterSpacing: '0.18em', textTransform: 'uppercase', opacity: 0.8 }}>GATE CSE tracker</div>
        <h1 style={{ margin: '18px 0 12px', fontSize: '42px', lineHeight: 1.05, letterSpacing: '-0.06em' }}>Track your prep with clarity.</h1>
        <p style={{ margin: 0, maxWidth: '420px', lineHeight: 1.7, color: 'rgba(255,255,255,0.8)' }}>Stay consistent, improve weak areas, and turn daily study into measurable progress with a modern dashboard built around your real SQLite data.</p>
        <div style={{ marginTop: '28px', display: 'grid', gap: '12px', maxWidth: '320px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '12px', padding: '12px 14px' }}><span style={{ fontSize: '18px' }}>✓</span> Daily logs & PYQ tracking</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '12px', padding: '12px 14px' }}><span style={{ fontSize: '18px' }}>✓</span> Mock test insights & scores</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '12px', padding: '12px 14px' }}><span style={{ fontSize: '18px' }}>✓</span> Planner, notes & reports</div>
        </div>
      </div>
      <div style={{ padding: '36px 30px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ width: '100%', maxWidth: '380px' }}>
          <div style={{ display: 'flex', gap: '8px', padding: '5px', background: '#f4f5fb', borderRadius: '12px', marginBottom: '22px' }}>
            <button type="button" onClick={() => setMode('login')} style={{ flex: 1, border: 'none', borderRadius: '10px', padding: '11px 12px', fontWeight: 700, background: isLogin ? '#fff' : 'transparent', color: isLogin ? '#2a234c' : '#6d7288', boxShadow: isLogin ? '0 8px 18px rgba(118,104,245,0.12)' : 'none' }}>Login</button>
            <button type="button" onClick={() => setMode('register')} style={{ flex: 1, border: 'none', borderRadius: '10px', padding: '11px 12px', fontWeight: 700, background: !isLogin ? '#fff' : 'transparent', color: !isLogin ? '#2a234c' : '#6d7288', boxShadow: !isLogin ? '0 8px 18px rgba(118,104,245,0.12)' : 'none' }}>Create account</button>
          </div>
          <form onSubmit={onSubmit} style={{ display: 'grid', gap: '16px' }}>
            {!isLogin && <label style={{ display: 'grid', gap: '8px', color: '#3a3d4b', fontWeight: 600 }}>
              <span>Name</span>
              <input aria-label="Name" value={form.name} onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))} placeholder="Your full name" style={{ border: '1px solid #e6e8f1', borderRadius: '12px', padding: '12px 14px', fontSize: '15px', outline: 'none' }} required={!isLogin} />
            </label>}
            <label style={{ display: 'grid', gap: '8px', color: '#3a3d4b', fontWeight: 600 }}>
              <span>Email</span>
              <input aria-label="Email" type="email" value={form.email} onChange={(e) => setForm((prev) => ({ ...prev, email: e.target.value }))} placeholder="you@example.com" style={{ border: '1px solid #e6e8f1', borderRadius: '12px', padding: '12px 14px', fontSize: '15px', outline: 'none' }} required />
            </label>
            <label style={{ display: 'grid', gap: '8px', color: '#3a3d4b', fontWeight: 600 }}>
              <span>Password</span>
              <input aria-label="Password" type="password" value={form.password} onChange={(e) => setForm((prev) => ({ ...prev, password: e.target.value }))} placeholder="Minimum 6 characters" style={{ border: '1px solid #e6e8f1', borderRadius: '12px', padding: '12px 14px', fontSize: '15px', outline: 'none' }} required minLength="6" />
            </label>
            {error && <div style={{ borderRadius: '12px', background: '#fff1f1', border: '1px solid #ffd6d6', color: '#c23a3a', padding: '10px 12px', fontSize: '14px' }}>{error}</div>}
            <button type="submit" disabled={submitting} style={{ border: 'none', borderRadius: '12px', padding: '14px 16px', background: 'linear-gradient(135deg, #7668f5, #5d5ce0)', color: '#fff', fontWeight: 800, fontSize: '15px', boxShadow: '0 14px 22px rgba(118,104,245,0.24)', cursor: 'pointer' }}>
              {submitting ? 'Please wait...' : isLogin ? 'Login to workspace' : 'Create account'}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>;
}

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [data, setData] = useState({ dashboard: {}, logs: [], tests: [], practice: [], dpps: [], events: [], mockSchedules: [], deadlines: [], notes: [], reports: {}, focusSessions: [], topics: [], topicAnalysis: [], topicReviews: [], mockMistakes: [], weeklyGoal: {} });
  const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [toast, setToast] = useState('');
  const [logSearch, setLogSearch] = useState(''); const [noteSearch, setNoteSearch] = useState('');
  const [session, setSession] = useState(() => getStoredSession());
  const [focus, setFocus] = useState(() => {
    try { return JSON.parse(localStorage.getItem('gate_tracker_focus') || 'null'); } catch { return null; }
  });
  const strictFocusActive = Boolean(focus?.strictFocus && focus.running);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({ name: '', email: '', password: '' });
  const [authLoading, setAuthLoading] = useState(false);

  const refresh = async (initial = false) => {
    if (!session) return;
    if (initial) setLoading(true);
    try {
      const [dashboard, logs, tests, practice, dpps, events, mockSchedules, deadlines, notes, reports, focusSessions, topics, topicAnalysis, topicReviews, mockMistakes, weeklyGoal] = await Promise.all([
        api('/api/dashboard'), api('/api/daily-logs'), api('/api/mock-tests'), api('/api/practice-tests'),
        api('/api/pending-dpps'), api('/api/planner-events'), api('/api/mock-schedules'), api('/api/topic-deadlines'), api('/api/notes'), api('/api/reports'),
        api('/api/focus-sessions'), api('/api/topics'), api('/api/topic-analysis'), api('/api/topic-reviews'),
        api('/api/mock-mistakes'), api('/api/weekly-goals'),
      ]);
      setData({ dashboard, logs, tests, practice, dpps, events, mockSchedules, deadlines, notes, reports, focusSessions, topics, topicAnalysis, topicReviews, mockMistakes, weeklyGoal }); setError('');
    } catch (err) {
      const message = err.message || 'Could not connect to the local tracker API.';
      if (message.toLowerCase().includes('authentication') || message.includes('401') || message.toLowerCase().includes('invalid')) {
        clearSession(); setSession(null); setError('Your session expired. Please login again.');
        return;
      }
      setError(message);
    } finally { setLoading(false); }
  };
  useEffect(() => { if (!session) { setLoading(false); return; } refresh(true); }, [session]);
  useEffect(() => {
    if (strictFocusActive) setPage('focus');
  }, [strictFocusActive]);
  useEffect(() => {
    if (focus) localStorage.setItem('gate_tracker_focus', JSON.stringify(focus));
    else localStorage.removeItem('gate_tracker_focus');
  }, [focus]);
  useEffect(() => { if (!toast) return undefined; const timer = setTimeout(() => setToast(''), 3000); return () => clearTimeout(timer); }, [toast]);
  const handleAuthSubmit = async (event) => {
    event.preventDefault();
    setAuthLoading(true); setError('');
    try {
      const endpoint = authMode === 'login' ? '/api/auth/login' : '/api/auth/register';
      const payload = authMode === 'login' ? { email: authForm.email, password: authForm.password } : { name: authForm.name, email: authForm.email, password: authForm.password };
      const response = await api(endpoint, { method: 'POST', body: JSON.stringify(payload) });
      if (!response?.token) throw new Error('Authentication failed.');
      saveToken(response.token);
      saveSession({ token: response.token, user: response.user });
      setSession({ token: response.token, user: response.user });
      setAuthForm({ name: '', email: '', password: '' });
      setPage('dashboard');
      setToast(authMode === 'login' ? 'Welcome back!' : 'Account created successfully!');
    } catch (err) {
      setError(err.message || 'Unable to sign in right now.');
    } finally { setAuthLoading(false); }
  };
  const handleLogout = () => {
    clearSession();
    setSession(null);
    setPage('dashboard');
    setError('');
    setToast('Logged out');
  };
  const act = async (callback, message) => { try { await callback(); await refresh(); setToast(message); } catch (err) { setError(err.message); } };
  const remove = (url, label) => act(() => api(url, { method: 'DELETE' }), `${label} removed`);
  const toggle = (url, done) => act(() => send(url, 'PATCH', { completed: !done }), done ? 'Marked in progress' : 'Marked complete');
  const active = navItems.find(([id]) => id === page);

  if (!session) {
    return <AuthScreen form={authForm} setForm={setAuthForm} mode={authMode} setMode={setAuthMode} submitting={authLoading} onSubmit={handleAuthSubmit} error={error} />;
  }

  return <div className={`app-shell ${strictFocusActive ? 'strict-focus-shell' : ''}`}>
    {!strictFocusActive && <aside className="sidebar">
      <div className="brand-wrap"><div className="brand-mark"><GraduationCap size={23} /></div><div><div className="brand-name">GATE CSE</div><div className="brand-sub">Prep workspace</div></div></div>
      <div className="nav-caption">YOUR SPACE</div><nav className="nav-links">{navItems.map(([id, label, Icon], i) => <div key={id}>{i === 8 && <div className="nav-caption library-caption">LIBRARY & INSIGHTS</div>}<button className={`nav-item ${page === id ? 'active' : ''}`} onClick={() => setPage(id)}><Icon size={18} /><span>{label}</span>{page === id && <ChevronRight size={15} className="nav-chevron" />}</button></div>)}</nav>
      <div className="sidebar-spacer" /><div className="focus-card"><div className="focus-icon"><Flame size={17} /></div><p className="mini-label">Small steps, daily</p><strong>{data.dashboard?.stats?.totalHours ?? 0}<span> hrs logged</span></strong><div className="focus-progress"><i style={{ width: `${Math.min(100, (data.dashboard?.stats?.totalHours || 0) / 200 * 100)}%` }} /></div><small>Keep your GATE goal in sight.</small></div>
      <div className="profile-row"><div className="avatar">{(session.user?.name || 'G').charAt(0).toUpperCase()}</div><div><b>{session.user?.name || 'My preparation'}</b><small>{session.user?.email || 'GATE CSE · 2027'}</small></div><button type="button" onClick={handleLogout} style={{ marginLeft: 'auto', border: '1px solid #ede9ff', background: '#f6f3ff', color: '#6657d8', borderRadius: '8px', padding: '6px 8px', fontSize: '11px', fontWeight: 700 }}>Logout</button></div>
    </aside>}
    <main className="main-panel">{!strictFocusActive && <header className="topbar"><div><div className="breadcrumb">Workspace <span>/</span> {active?.[1]}</div><p className="eyebrow">{new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</p><h1>{titles[page]}</h1></div><div className="top-actions"><div className="status-pill"><span /> SQLite synced</div><button className="icon-btn" title="Refresh data" onClick={() => refresh()}><Activity size={18} /></button></div></header>}
      {error && <div className="error-banner"><span>{error}</span><button onClick={() => setError('')} aria-label="Dismiss"><X size={17} /></button></div>}
      {loading ? <div className="loading"><div className="loader" />Loading your study workspace…</div> : <div className="page-content">
        {page === 'dashboard' && <Dashboard data={data} navigate={setPage} act={act} topics={data.topics} />}
        {page === 'focus' && <FocusSessions focus={focus} setFocus={setFocus} sessions={data.focusSessions} topics={data.topics} events={data.events} act={act} setError={setError} />}
        {page === 'logs' && <Logs logs={data.logs} deadlines={data.deadlines} topics={data.topics} act={act} remove={remove} toggle={toggle} search={logSearch} setSearch={setLogSearch} />}
        {page === 'insights' && <Insights reports={data.reports} logs={data.logs} tests={data.tests} practice={data.practice} />}
        {page === 'topic-analysis' && <TopicAnalysis topics={data.topicAnalysis} />}
        {page === 'search' && <GlobalSearch data={data} navigate={setPage} />}
        {page === 'tests' && <Tests data={data} topics={data.topics} act={act} remove={remove} toggle={toggle} />}
        {page === 'planner' && <Planner events={data.events} mockSchedules={data.mockSchedules} topics={data.topics} act={act} remove={remove} toggle={toggle} setError={setError} />}
        {page === 'notes' && <Notes notes={data.notes} topics={data.topics} act={act} remove={remove} search={noteSearch} setSearch={setNoteSearch} />}
        {page === 'reports' && <Reports reports={data.reports} data={data} />}
      </div>}
      {!strictFocusActive && <footer className="footer">Your progress, one focused session at a time <span>·</span> All data stays in your SQLite database</footer>}
    </main>{toast && <div className="toast"><CheckCircle2 size={18} />{toast}</div>}
  </div>;
}
function StatCard({ icon: Icon, label, value, note, tone }) { return <div className={`stat-card tone-${tone}`}><div className="stat-top"><div className="stat-icon"><Icon size={19} /></div><span className="stat-note">{note}</span></div><div className="stat-value">{value}</div><div className="stat-label">{label}</div></div>; }
function SectionTitle({ eyebrow, title, action }) { return <div className="panel-header"><div><p className="eyebrow">{eyebrow}</p><h3>{title}</h3></div>{action}</div>; }
function Empty({ title, detail }) { return <div className="empty-state"><div className="empty-icon"><BookOpen size={20} /></div><b>{title}</b><span>{detail}</span></div>; }
function Intro({ title, text, icon: Icon, count, suffix }) { return <div className="page-intro"><div><h2>{title}</h2><p>{text}</p></div>{Icon && <div className="intro-metric"><Icon size={17} /><b>{count}</b><span>{suffix}</span></div>}</div>; }
function EditButton({ label, onClick }) { return <button type="button" className="row-action edit-action" aria-label={`Edit ${label}`} title={`Edit ${label}`} onClick={onClick}><Pencil size={14} /><span>Edit</span></button>; }
function Accountability({ reviews, weeklyGoal, topics, act }) {
  const [reviewForm, setReviewForm] = useState({ subject: '', topic: '', intervalDays: '3', notes: '' });
  const [targets, setTargets] = useState({ studyHours: '5', topics: '5', pyqs: '100', tests: '3' });
  useEffect(() => {
    setTargets({
      studyHours: String(weeklyGoal.targets?.studyHours ?? 5),
      topics: String(weeklyGoal.targets?.topics ?? 5),
      pyqs: String(weeklyGoal.targets?.pyqs ?? 100),
      tests: String(weeklyGoal.targets?.tests ?? 3),
    });
  }, [weeklyGoal.weekStart, weeklyGoal.targets?.studyHours, weeklyGoal.targets?.topics, weeklyGoal.targets?.pyqs, weeklyGoal.targets?.tests]);
  const updateReview = (event) => setReviewForm((form) => ({ ...form, [event.target.name]: event.target.value }));
  const updateTargets = (event) => setTargets((form) => ({ ...form, [event.target.name]: event.target.value }));
  const saveReview = (event) => {
    event.preventDefault();
    act(async () => {
      await send('/api/topic-reviews', 'POST', reviewForm);
      setReviewForm({ subject: '', topic: '', intervalDays: '3', notes: '' });
    }, 'Topic review scheduled');
  };
  const saveGoals = (event) => {
    event.preventDefault();
    act(() => send('/api/weekly-goals', 'PUT', targets), 'Weekly goals updated');
  };
  const goalRows = [
    ['Study hours', 'studyHours', 'h'],
    ['Topics studied', 'topics', ''],
    ['PYQs attempted', 'pyqs', ''],
    ['Tests completed', 'tests', ''],
  ];
  const dueReviews = reviews.filter((review) => review.next_review_date <= today());
  return <section className="accountability-grid">
    <div className="panel weekly-goals-panel">
      <SectionTitle eyebrow={`WEEKLY REVIEW · ${shortDate(weeklyGoal.weekStart)} – ${shortDate(weeklyGoal.weekEnd)}`} title="Goals & progress" />
      <form className="goal-target-form" onSubmit={saveGoals}>
        <Field label="Study hours" name="studyHours" type="number" min="0" max="168" step="0.5" value={targets.studyHours} onChange={updateTargets} />
        <Field label="Topics" name="topics" type="number" min="0" max="500" value={targets.topics} onChange={updateTargets} />
        <Field label="PYQs" name="pyqs" type="number" min="0" max="10000" value={targets.pyqs} onChange={updateTargets} />
        <Field label="Tests" name="tests" type="number" min="0" max="100" value={targets.tests} onChange={updateTargets} />
        <button className="secondary-btn">Save targets</button>
      </form>
      <div className="goal-progress-list">{goalRows.map(([label, key, unit]) => {
        const actual = weeklyGoal.actuals?.[key] ?? 0;
        const target = weeklyGoal.targets?.[key] ?? 0;
        const progress = weeklyGoal.progress?.[key] ?? 0;
        return <div className="goal-progress-row" key={key}>
          <div className="goal-progress-heading"><b>{label}</b><span>{fmt(actual, key === 'studyHours' ? 1 : 0)}{unit} / {fmt(target, key === 'studyHours' ? 1 : 0)}{unit}</span></div>
          <div className="goal-progress-track"><i style={{ width: `${progress}%` }} /></div>
        </div>;
      })}</div>
      <div className="weekly-review-note"><Sparkles size={15} /><span>{(weeklyGoal.review || ['Set your weekly targets and track progress here.']).join(' · ')}</span></div>
    </div>
    <div className="panel revision-panel">
      <SectionTitle eyebrow={`${dueReviews.length} DUE NOW`} title="Spaced revision" />
      <form className="revision-form" onSubmit={saveReview}>
        <Field label="Subject" name="subject" value={reviewForm.subject} onChange={updateReview} suggestions={SUBJECTS} placeholder="Choose a subject" required />
        <Field label="Topic" name="topic" value={reviewForm.topic} onChange={updateReview} suggestions={topicSuggestions(topics, reviewForm.subject)} placeholder="Choose or enter a topic" required />
        <Field label="Review again in (days)" name="intervalDays" type="number" min="1" max="365" value={reviewForm.intervalDays} onChange={updateReview} required />
        <Field label="Note (optional)" name="notes" value={reviewForm.notes} onChange={updateReview} placeholder="What should you revisit?" />
        <button className="primary-btn"><Plus size={15} />Schedule review</button>
      </form>
      {reviews.length ? <div className="revision-list">{reviews.map((review) => {
        const due = review.next_review_date <= today();
        return <div className={`revision-row ${due ? 'revision-due' : ''}`} key={review.id}>
          <div className="revision-mark"><RotateCcw size={15} /></div>
          <div className="revision-copy"><b>{review.topic}</b><span>{review.subject} · {due ? 'Due' : 'Next'} {shortDate(review.next_review_date)} · every {review.interval_days}d</span>{review.notes && <small>{review.notes}</small>}</div>
          {due && <button className="revision-done" type="button" onClick={() => act(() => api(`/api/topic-reviews/${review.id}`, { method: 'PATCH' }), 'Review completed; next reminder scheduled')}>Reviewed</button>}
          <button className="row-action danger" type="button" aria-label={`Remove ${review.topic} review`} onClick={() => act(() => api(`/api/topic-reviews/${review.id}`, { method: 'DELETE' }), 'Review reminder removed')}><Trash2 size={14} /></button>
        </div>;
      })}</div> : <Empty title="No topics scheduled" detail="Add a topic above to start a spaced-revision cycle." />}
    </div>
  </section>;
}
function MockCalendar({ mockSchedules = [], navigate }) {
  const [visibleMonth, setVisibleMonth] = useState(() => {
    const date = new Date();
    return new Date(date.getFullYear(), date.getMonth(), 1);
  });
  const [selectedDate, setSelectedDate] = useState(today());
  const monthName = visibleMonth.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  const first = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth(), 1);
  const gridStart = new Date(first.getFullYear(), first.getMonth(), first.getDate() - ((first.getDay() + 6) % 7));
  const days = Array.from({ length: 42 }, (_, index) => {
    const date = new Date(gridStart.getFullYear(), gridStart.getMonth(), gridStart.getDate() + index);
    const iso = toISODate(date);
    return {
      date,
      iso,
      inMonth: date.getMonth() === visibleMonth.getMonth(),
      items: mockSchedules.filter((item) => item.event_date === iso),
    };
  });
  const moveMonth = (amount) => setVisibleMonth((month) => new Date(month.getFullYear(), month.getMonth() + amount, 1));
  const dayItems = mockSchedules.filter((item) => item.event_date === selectedDate);
  return <section className="panel dashboard-mock-calendar">
    <SectionTitle eyebrow="SPECIAL CALENDAR" title="Mock test schedule" action={<button className="text-link" type="button" onClick={() => navigate('planner')}>Manage mocks <ChevronRight size={14} /></button>} />
    <div className="dashboard-mock-calendar-layout">
      <div className="dashboard-mock-month">
        <div className="dashboard-mock-toolbar">
          <b>{monthName}</b>
          <div>
            <button className="icon-btn" type="button" onClick={() => moveMonth(-1)} aria-label="Previous mock calendar month"><ChevronLeft size={16} /></button>
            <button className="secondary-btn" type="button" onClick={() => { const date = new Date(); setVisibleMonth(new Date(date.getFullYear(), date.getMonth(), 1)); setSelectedDate(today()); }}>Today</button>
            <button className="icon-btn" type="button" onClick={() => moveMonth(1)} aria-label="Next mock calendar month"><ChevronRight size={16} /></button>
          </div>
        </div>
        <div className="dashboard-mock-grid dashboard-mock-weekdays">{['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day) => <span key={day}>{day}</span>)}</div>
        <div className="dashboard-mock-grid">
          {days.map(({ date, iso, inMonth, items }) => <button key={iso} type="button" className={`dashboard-mock-day ${inMonth ? '' : 'outside-month'} ${selectedDate === iso ? 'selected' : ''} ${iso === today() ? 'is-today' : ''}`} onClick={() => setSelectedDate(iso)}>
            <span>{date.getDate()}</span>
            {items.slice(0, 2).map((item) => <i key={item.id} className={item.status === 'Completed' ? 'completed' : ''}>{item.name}</i>)}
            {items.length > 2 && <small>+{items.length - 2}</small>}
          </button>)}
        </div>
      </div>
      <aside className="dashboard-mock-agenda">
        <p className="eyebrow">SELECTED DATE</p>
        <h4>{shortDate(selectedDate)}</h4>
        {dayItems.length ? dayItems.map((item) => <article className="dashboard-mock-agenda-item" key={item.id}>
          <div><b>{item.name}</b><span>{item.start_time && item.end_time ? `${formatTime(item.start_time)} – ${formatTime(item.end_time)} · ` : ''}{item.subject || 'Full syllabus'}</span>{item.notes && <small>{item.notes}</small>}</div>
          <strong className={item.status === 'Completed' ? 'complete' : ''}>{item.status}</strong>
        </article>) : <Empty title="No mock scheduled" detail="Choose another date or add one in the planner." />}
      </aside>
    </div>
  </section>;
}
function Dashboard({ data, navigate, act, topics }) {
  const [gateDate, setGateDate] = useState(data.dashboard?.gateExamDate || '2027-02-01');
  const [agendaDate, setAgendaDate] = useState(today());
  const [activityDate, setActivityDate] = useState(today());
  const { stats = {}, weeklyTrend = [], subjectChart = [], latestMockTests = [], recentLogs = [] } = data.dashboard || {};
  useEffect(() => setGateDate(data.dashboard?.gateExamDate || '2027-02-01'), [data.dashboard?.gateExamDate]);
  const dailyActivityLogs = data.logs.filter((log) => log.date === activityDate);
  const dailyFocusSessions = data.focusSessions.filter((session) => session.date === activityDate);
  const dailyLoggedHours = dailyActivityLogs.reduce((sum, log) => sum + Number(log.hours || 0), 0);
  const dailyFocusMinutes = dailyFocusSessions.reduce((sum, session) => sum + Number(session.duration_minutes || 0), 0);
  const completedPlans = data.events.filter((event) => event.completed && event.event_date === agendaDate).length;
  const plannedEvents = [...data.events].filter((event) => !event.completed && event.event_date === agendaDate)
    .sort((a, b) => (a.start_time || '').localeCompare(b.start_time || '') || Number(a.priority) - Number(b.priority));
  const streakMessage = stats.streak >= 30 ? 'Legendary consistency!' : stats.streak >= 7 ? 'You are on fire!' : stats.streak >= 3 ? 'Momentum is building!' : stats.streak ? 'Good start—keep going.' : 'Start a new streak today.';
  return <>
    <div className="welcome-banner"><div className="welcome-copy"><div className="welcome-label"><Sparkles size={14} /> YOUR PREPARATION, AT A GLANCE</div><h2>Make today count.</h2><p>Build consistency, understand your progress, and turn weak spots into strengths.</p><button className="banner-btn" onClick={() => navigate('logs')}><Plus size={16} /> Log a study session</button></div><div className="welcome-art"><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><div className="art-center"><GraduationCap size={40} /></div><div className="art-dot dot-a" /><div className="art-dot dot-b" /></div><div className="banner-sheen" /></div>
    <section className="dashboard-highlights">
      <article className="streak-card"><div className="highlight-icon streak-icon"><Flame size={20} /></div><div><span className="highlight-kicker">CURRENT STREAK</span><strong>{stats.streak || 0} <small>days</small></strong><p>{streakMessage}</p></div></article>
      <article className="gate-countdown-card"><div className="highlight-icon gate-icon"><Target size={20} /></div><div className="gate-count-copy"><span className="highlight-kicker">GATE EXAM COUNTDOWN</span><strong>{data.dashboard?.daysToGate > 0 ? data.dashboard.daysToGate : data.dashboard?.daysToGate === 0 ? 'Today' : 'Completed'}</strong><p>{shortDate(data.dashboard?.gateExamDate)}</p></div><form className="gate-date-control" onSubmit={(event) => { event.preventDefault(); act(() => send('/api/settings/gate-date', 'PUT', { date: gateDate }), 'GATE exam date updated'); }}><label htmlFor="gate-date">Exam date</label><input id="gate-date" type="date" value={gateDate} onChange={(event) => setGateDate(event.target.value)} /><button className="secondary-btn">Save date</button></form></article>
    </section>
    <MockCalendar mockSchedules={data.mockSchedules} navigate={navigate} />
    <section className="stats-grid"><StatCard icon={Clock3} label="Study log hours" value={`${fmt(stats.totalHours, 2)}h`} note="Daily entries & planner" tone="violet" /><StatCard icon={Play} label="Focus timer hours" value={`${fmt(stats.focusHours, 2)}h`} note={`${stats.focusSessionsToday || 0} today · ${stats.focusMinutesToday || 0} min`} tone="cyan" /><StatCard icon={BookOpen} label="PYQs practiced" value={stats.totalPyqs || 0} note="Questions" tone="cyan" /><StatCard icon={Target} label="Question accuracy" value={`${fmt(stats.averageAccuracy)}%`} note="Overall" tone="green" /><StatCard icon={Trophy} label="Mock tests" value={stats.mockTestsCount || 0} note={`Avg ${fmt(stats.averageScore)} marks`} tone="amber" /><StatCard icon={ClipboardList} label="Practice tests" value={stats.practiceTestsCount || 0} note="DPPs & tests" tone="pink" /></section>
    <Accountability reviews={data.topicReviews} weeklyGoal={data.weeklyGoal} topics={topics} act={act} />
    <section className="content-grid">
      <div className="panel"><SectionTitle eyebrow="CONSISTENCY" title="Study log & focus time this week" action={<div className="chart-legend"><span className="log-legend">Study logs</span><span className="focus-legend">Focus timer</span></div>} /><div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={weeklyTrend} margin={{ top: 12, right: 10, bottom: 0, left: -18 }}><defs><linearGradient id="hoursFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7668f5" stopOpacity={0.23} /><stop offset="95%" stopColor="#7668f5" stopOpacity={0} /></linearGradient></defs><CartesianGrid vertical={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: '#8c93a5', fontSize: 12 }} dy={10} /><YAxis axisLine={false} tickLine={false} tick={{ fill: '#9da3b2', fontSize: 11 }} /><Tooltip contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12, boxShadow: '0 12px 30px #25304a17' }} /><Area type="monotone" dataKey="hours" name="Study log hours" stroke="#7668f5" strokeWidth={2.5} fill="url(#hoursFill)" activeDot={{ r: 5 }} /><Area type="monotone" dataKey="focusHours" name="Focus timer hours" stroke="#31ad91" strokeWidth={2.5} fill="none" activeDot={{ r: 5 }} /></AreaChart></ResponsiveContainer></div></div>
      <div className="panel"><SectionTitle eyebrow="SUBJECT BREAKDOWN" title="Practice accuracy" action={<button className="text-link" onClick={() => navigate('reports')}>View report <ChevronRight size={14} /></button>} />{subjectChart.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><BarChart data={subjectChart} margin={{ top: 12, right: 8, bottom: 0, left: -18 }}><CartesianGrid vertical={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#8c93a5', fontSize: 11 }} interval={0} /><YAxis domain={[0, 100]} axisLine={false} tickLine={false} tick={{ fill: '#9da3b2', fontSize: 11 }} /><Tooltip formatter={(value) => [`${value}%`, 'Accuracy']} contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12 }} /><Bar dataKey="accuracy" fill="#34b89a" radius={[6, 6, 0, 0]} maxBarSize={36} /></BarChart></ResponsiveContainer></div> : <Empty title="Your subject chart is waiting" detail="Add daily logs with PYQ practice to see accuracy here." />}</div>
    </section>
    <section className="panel daily-activity-panel">
      <SectionTitle eyebrow="DAILY TIME SUMMARY" title="Study time by day" action={<label className="activity-date-picker"><span>Choose date</span><input aria-label="Show daily study and focus time for date" type="date" value={activityDate} onChange={(event) => setActivityDate(event.target.value)} /></label>} />
      <div className="daily-activity-totals">
        <article className="daily-time-card log-time-card"><span>Daily log time</span><strong>{fmt(dailyLoggedHours, 2)} <small>hrs</small></strong><p>{dailyActivityLogs.length} {dailyActivityLogs.length === 1 ? 'entry' : 'entries'} logged</p></article>
        <article className="daily-time-card focus-time-card"><span>Focus timer time</span><strong>{Math.floor(dailyFocusMinutes / 60)}<small>h</small> {dailyFocusMinutes % 60}<small>m</small></strong><p>{dailyFocusSessions.length} completed {dailyFocusSessions.length === 1 ? 'session' : 'sessions'}</p></article>
      </div>
      <div className="daily-activity-details">
        <div><h4>Daily log entries</h4>{dailyActivityLogs.length ? <div className="daily-activity-list">{dailyActivityLogs.map((log) => <div className="daily-activity-row" key={`log-${log.id}`}><span className="daily-activity-icon log-activity-icon"><BookOpen size={15} /></span><div><b>{log.subject}</b><small>{log.topic || 'Study entry'}</small></div><strong>{fmt(log.hours, 2)} h</strong></div>)}</div> : <p className="daily-activity-empty">No daily study entries for this date.</p>}</div>
        <div><h4>Completed focus sessions</h4>{dailyFocusSessions.length ? <div className="daily-activity-list">{dailyFocusSessions.map((item) => <div className="daily-activity-row" key={`focus-${item.id}`}><span className="daily-activity-icon focus-activity-icon"><Play size={14} /></span><div><b>{item.subject}</b><small>{item.topic || 'Focus session'}</small></div><strong>{Number(item.duration_minutes || 0)} min</strong></div>)}</div> : <p className="daily-activity-empty">No completed focus sessions for this date.</p>}</div>
      </div>
    </section>
    <section className="bottom-grid"><div className="panel"><SectionTitle eyebrow="RECENT ACTIVITY" title="Latest study logs" action={<button className="text-link" onClick={() => navigate('logs')}>All logs <ChevronRight size={14} /></button>} />{recentLogs.length ? <LogTable logs={recentLogs} compact /> : <Empty title="No sessions logged yet" detail="Your study activity will show up here." />}</div><div className="panel"><SectionTitle eyebrow="PLANNER SUMMARY" title="Planned sessions" action={<button className="text-link" onClick={() => navigate('planner')}>Open planner <ChevronRight size={14} /></button>} /><label className="agenda-date-picker"><span>Show sessions for</span><input aria-label="Show planned sessions for date" type="date" value={agendaDate} onChange={(event) => setAgendaDate(event.target.value)} /></label><div className="planner-summary-counts"><span><b>{plannedEvents.length}</b> planned</span><span><b>{completedPlans}</b> completed</span></div>{plannedEvents.length ? <div className="agenda-list agenda-scroll" aria-label={`Planned study sessions for ${agendaDate}`}>{plannedEvents.map((event) => <div className="agenda-item" key={event.id}><button className="check-button agenda-complete" type="button" onClick={() => act(() => send(`/api/planner-events/${event.id}`, 'PATCH', { completed: true }), 'Session completed and added to daily entry')} aria-label={`Mark ${event.subject} ${event.topic || 'study session'} complete`} title="Mark complete"><Check size={14} /><span>Complete</span></button><div className="agenda-date"><b>{new Date(`${event.event_date}T12:00:00`).toLocaleDateString('en-US', { day: '2-digit' })}</b><span>{new Date(`${event.event_date}T12:00:00`).toLocaleDateString('en-US', { month: 'short' })}</span></div><div className="agenda-desc"><b>{event.subject}</b><span>{event.start_time && event.end_time ? `${formatTime(event.start_time)} – ${formatTime(event.end_time)} · ` : ''}{event.topic || 'Study session'} · {fmt(event.hours)}h{event.note ? ` · ${event.note}` : ''}</span>{event.link_url && <a className="agenda-resource-link" href={event.link_url} target="_blank" rel="noopener noreferrer"><Link2 size={13} />Open study link</a>}</div><ChevronRight size={16} /></div>)}</div> : <Empty title="No planned sessions for this date" detail="Choose another date or add a session in the planner." />}</div></section>
    <section className="bottom-grid"><div className="panel"><SectionTitle eyebrow="FOCUS HISTORY" title="Recent completed sessions" action={<button className="text-link" onClick={() => navigate('focus')}>Open timer <ChevronRight size={14} /></button>} />{data.focusSessions.length ? <div className="focus-history-list">{data.focusSessions.slice(0, 4).map((item) => <div className="focus-history-row" key={item.id}><span className="focus-history-clock"><Clock3 size={15} /></span><div><b>{item.topic || 'Focus session'}</b><small>{item.subject} · {shortDate(item.date)}</small></div><strong>{item.duration_minutes} min</strong></div>)}</div> : <Empty title="Focus timer history will appear here" detail="Complete a timer session to save it to your overview." />}</div><div className="panel"><SectionTitle eyebrow="MOCK TESTS" title="Recent test scores" action={<button className="text-link" onClick={() => navigate('tests')}>Track tests <ChevronRight size={14} /></button>} />{latestMockTests.length ? <MockTable tests={latestMockTests} /> : <Empty title="No mock test results yet" detail="Record your first mock to start tracking scores." />}</div></section>
  </>;
}
function FocusSessions({ focus, setFocus, sessions, topics, events, act, setError }) {
  const [draft, setDraft] = useState(() => {
    const plan = events.find((event) => event.event_date === today() && !event.completed);
    return { subject: plan?.subject || SUBJECTS[0], topic: plan?.topic || '', durationMinutes: 30, strictFocus: true };
  });
  const [now, setNow] = useState(Date.now());
  const [saving, setSaving] = useState(false);
  const savingRef = useRef(false);
  const autoSaveAttempted = useRef(false);
  const strictFullscreenRef = useRef(false);
  const wakeLockRef = useRef(null);
  const [wakeLockStatus, setWakeLockStatus] = useState('');
  const [subjectFilter, setSubjectFilter] = useState('All subjects');
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  const [topicQuery, setTopicQuery] = useState('');
  useEffect(() => {
    if (!focus?.running) return undefined;
    const interval = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(interval);
  }, [focus?.running]);
  useEffect(() => {
    if (!focus?.strictFocus) {
      if (strictFullscreenRef.current && document.fullscreenElement) {
        document.exitFullscreen().catch(() => setError('Could not exit fullscreen after the focus session ended.'));
      }
      strictFullscreenRef.current = false;
    }
  }, [focus?.strictFocus]);
  useEffect(() => {
    let active = true;
    if (!focus?.strictFocus || !focus.running) return undefined;
    if (!navigator.wakeLock?.request) {
      setWakeLockStatus('Keep your device awake in its power settings.');
      return undefined;
    }
    navigator.wakeLock.request('screen').then((lock) => {
      if (!active) {
        lock.release().catch(() => {});
        return;
      }
      wakeLockRef.current = lock;
      setWakeLockStatus('Screen wake lock is active.');
      lock.addEventListener('release', () => {
        if (wakeLockRef.current === lock) wakeLockRef.current = null;
      }, { once: true });
    }).catch(() => {
      if (active) setWakeLockStatus('Screen may turn off; adjust your device power settings if needed.');
    });
    return () => {
      active = false;
      const lock = wakeLockRef.current;
      wakeLockRef.current = null;
      if (lock) lock.release().catch(() => {});
    };
  }, [focus?.strictFocus, focus?.running]);
  const elapsedSeconds = focus ? focus.elapsedSeconds + (focus.running ? Math.max(0, Math.floor((now - focus.startedAt) / 1000)) : 0) : 0;
  const remainingSeconds = focus ? Math.max(0, focus.durationMinutes * 60 - elapsedSeconds) : 0;
  const timeLabel = (seconds) => `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
  const saveCompleted = async () => {
    if (!focus || savingRef.current || elapsedSeconds <= 0) return;
    savingRef.current = true;
    autoSaveAttempted.current = true;
    setSaving(true);
    const plannedMinutes = Math.min(1440, Math.max(1, Math.floor(Number(focus.durationMinutes) || 30)));
    const durationMinutes = Math.max(1, Math.min(plannedMinutes, Math.ceil(Math.min(elapsedSeconds, plannedMinutes * 60) / 60)));
    try {
      await send('/api/focus-sessions', 'POST', { date: focus.date || today(), subject: focus.subject || SUBJECTS[0], topic: focus.topic, durationMinutes });
      setFocus(null);
      await refresh();
      setToast(`Saved ${durationMinutes} focused minutes`);
    } catch (error) {
      setError(error.message || 'Could not save this focus session.');
    } finally {
      savingRef.current = false;
      setSaving(false);
    }
  };
  useEffect(() => {
    if (focus?.running && remainingSeconds === 0 && !autoSaveAttempted.current) {
      autoSaveAttempted.current = true;
      saveCompleted();
    }
  }, [focus, remainingSeconds]);
  const startSession = () => {
    autoSaveAttempted.current = false;
    const strictFocus = Boolean(draft.strictFocus);
    if (strictFocus && document.documentElement.requestFullscreen) {
      document.documentElement.requestFullscreen().then(() => {
        strictFullscreenRef.current = true;
      }).catch(() => setError('Fullscreen was blocked. The strict timer will still run; use your browser fullscreen shortcut for fewer distractions.'));
    } else if (strictFocus) {
      setError('Fullscreen is not supported by this browser. The strict timer will still run.');
    }
    setWakeLockStatus('');
    setFocus({ ...draft, strictFocus, durationMinutes: Number(draft.durationMinutes), date: today(), startedAt: Date.now(), elapsedSeconds: 0, running: true });
  };
  const pauseSession = () => setFocus({ ...focus, elapsedSeconds, startedAt: null, running: false });
  const resumeSession = () => {
    autoSaveAttempted.current = false;
    setFocus({ ...focus, startedAt: Date.now(), running: true });
  };
  const resetSession = () => { setFocus(null); autoSaveAttempted.current = false; };
  const filteredSessions = sessions.filter((item) => (subjectFilter === 'All subjects' || item.subject === subjectFilter)
    && (!fromDate || item.date >= fromDate) && (!toDate || item.date <= toDate));
  const focusMinutes = sessions.reduce((sum, item) => sum + Number(item.duration_minutes || 0), 0);
  const topicGroups = topics.reduce((groups, item) => {
    const subject = item.subject || 'General';
    const topic = item.topic?.trim();
    if (topic && (!topicQuery || `${subject} ${topic}`.toLowerCase().includes(topicQuery.toLowerCase()))) {
      groups[subject] = [...(groups[subject] || []), topic];
    }
    return groups;
  }, {});
  if (focus?.strictFocus && focus.running) {
    return <section className="strict-focus-view" aria-label="Strict focus session">
      <div className="strict-focus-brand"><span className="strict-focus-brand-mark"><GraduationCap size={19} /></span>GATE CSE <span>·</span> FOCUS MODE</div>
      <div className="strict-focus-orb"><div className="strict-focus-orb-inner"><span>{remainingSeconds === 0 ? 'SESSION COMPLETE' : 'STAY WITH IT'}</span><strong>{timeLabel(remainingSeconds)}</strong><small>{focus.durationMinutes} minute focus block</small></div></div>
      <div className="strict-focus-task"><span>{focus.subject}</span><h2>{focus.topic || 'Focused study session'}</h2><p>{remainingSeconds === 0 ? (saving ? 'Saving your completed session…' : 'Session complete. If it was not saved, retry below.') : 'This timer continues if you switch apps or refresh the page.'}</p></div>
      <div className="strict-focus-status"><Shield size={16} /><span>No pause or stop controls are available until the timer ends.</span></div>
      {remainingSeconds === 0 && !saving && <button className="strict-focus-retry" type="button" onClick={() => { autoSaveAttempted.current = false; setError(''); saveCompleted(); }}><RotateCcw size={15} />Retry saving session</button>}
      {wakeLockStatus && <small className="strict-focus-wake">{wakeLockStatus}</small>}
      <p className="strict-focus-limit">Fullscreen reduces distractions, but your browser cannot block Windows shortcuts or switching to other apps.</p>
    </section>;
  }
  return <>
    <Intro title="Protect a little time for deep work." text="Start a focus block for a subject and topic. Completed timers are saved separately from daily study logs." icon={Clock3} count={`${Math.floor(focusMinutes / 60)}h ${focusMinutes % 60}m`} suffix="focused total" />
    <section className="focus-page-grid">
      <div className={`panel timer-panel ${focus?.running ? 'timer-running' : ''}`}>
        <div className="timer-orb"><div className="timer-orb-inner"><span>{focus?.running && remainingSeconds === 0 ? 'COMPLETE' : focus?.running ? 'FOCUS TIME' : focus ? 'PAUSED' : 'READY WHEN YOU ARE'}</span><strong>{focus ? timeLabel(remainingSeconds) : '30:00'}</strong><small>{focus ? `${focus.durationMinutes} min block` : 'Choose a focused block'}</small></div></div>
        {focus ? <div className="timer-task"><span>{focus.subject}</span><b>{focus.topic || 'Open focus session'}</b><small>{focus.running ? 'Timer is running; your session is saved when it completes.' : 'Paused. Resume when you are ready.'}</small></div> : <div className="timer-setup">
          <Field label="Subject" name="subject" value={draft.subject} onChange={(event) => setDraft((current) => ({ ...current, subject: event.target.value }))} suggestions={SUBJECTS} required />
          <Field label="Focus topic" name="topic" value={draft.topic} onChange={(event) => setDraft((current) => ({ ...current, topic: event.target.value }))} suggestions={topicSuggestions(topics, draft.subject)} placeholder="Choose or enter a topic" />
          <details className="focus-topic-library">
            <summary>Browse saved topics <span>{topics.length} topics</span></summary>
            <div className="topic-library-content">
              <input aria-label="Search saved topics" value={topicQuery} onChange={(event) => setTopicQuery(event.target.value)} placeholder="Search saved topics" />
              {Object.keys(topicGroups).length ? Object.entries(topicGroups).sort(([a], [b]) => a.localeCompare(b)).map(([subject, subjectTopics]) => <div className="topic-library-group" key={subject}><b>{subject}</b><div>{[...new Set(subjectTopics)].sort((a, b) => a.localeCompare(b)).map((topic) => <button type="button" className="topic-option" key={topic} onClick={() => setDraft((current) => ({ ...current, subject, topic }))}>{topic}</button>)}</div></div>) : <p className="topic-library-empty">No saved topics match. You can still type a new topic above.</p>}
            </div>
          </details>
          <Field label="Timer length" name="durationMinutes" value={String(draft.durationMinutes)} onChange={(event) => setDraft((current) => ({ ...current, durationMinutes: event.target.value }))} options={['30', '60', '90', '120', '180']} />
          <label className="strict-focus-option"><input type="checkbox" checked={draft.strictFocus} onChange={(event) => setDraft((current) => ({ ...current, strictFocus: event.target.checked }))} /><span><b>Strict focus mode</b><small>Fullscreen timer with no pause or finish controls</small></span><Maximize size={17} /></label>
          <button className="primary-btn timer-action" type="button" onClick={startSession}><Play size={17} />{draft.strictFocus ? 'Start strict focus' : 'Start focus session'}</button>
        </div>}
        {focus && <div className="timer-controls">
          {focus.running && <button className="secondary-btn" type="button" onClick={pauseSession} disabled={remainingSeconds === 0}><Pause size={15} />Pause</button>}
          {!focus.running && <button className="primary-btn" type="button" onClick={resumeSession}><Play size={15} />Resume</button>}
          <button className="secondary-btn" type="button" onClick={saveCompleted} disabled={saving || elapsedSeconds === 0}>{saving ? 'Saving…' : remainingSeconds === 0 ? 'Save completed session' : `Finish early & save · ${Math.max(1, Math.ceil(elapsedSeconds / 60))} min`}</button>
          <button className="row-action danger" type="button" onClick={resetSession} aria-label="Discard focus session"><RotateCcw size={16} /></button>
        </div>}
      </div>
      <div className="panel focus-guidance"><SectionTitle eyebrow="SESSION SUMMARY" title="Today's focus" /><div className="focus-summary-stats"><div><b>{sessions.filter((item) => item.date === today()).length}</b><span>completed sessions</span></div><div><b>{sessions.filter((item) => item.date === today()).reduce((sum, item) => sum + Number(item.duration_minutes || 0), 0)}m</b><span>focused minutes</span></div></div><p>Completed timers are stored in focus history and counted separately from daily study logs. A paused timer is kept in this browser so you can return to it later.</p><div className="focus-tip"><Flame size={17} /><span>Minimize distractions and focus on one topic until the timer ends.</span></div></div>
    </section>
    <div className="panel"><SectionTitle eyebrow="SAVED ACTIVITY" title={`${filteredSessions.length} completed focus sessions`} /><div className="record-filters"><Field label="Subject" name="sessionSubject" value={subjectFilter} onChange={(event) => setSubjectFilter(event.target.value)} options={['All subjects', ...new Set(sessions.map((item) => item.subject).filter(Boolean))]} /><Field label="From" name="fromDate" type="date" value={fromDate} onChange={(event) => setFromDate(event.target.value)} /><Field label="To" name="toDate" type="date" value={toDate} onChange={(event) => setToDate(event.target.value)} /></div>{filteredSessions.length ? <div className="focus-history-list">{filteredSessions.map((item) => <div className="focus-history-row" key={item.id}><span className="focus-history-clock"><Clock3 size={15} /></span><div><b>{item.topic || 'Focus session'}</b><small>{item.subject} · {shortDate(item.date)}</small></div><strong>{item.duration_minutes} min</strong></div>)}</div> : <Empty title="No matching focus sessions" detail="Complete a timer or adjust the filters." />}</div>
  </>;
}
function LogTable({ logs, compact = false, onDelete, onEdit }) { return <div className="table-wrap"><table><thead><tr><th>Date</th><th>Subject / topic</th><th>Session</th><th>Study</th><th>PYQs</th><th>Accuracy</th>{!compact && <th />}</tr></thead><tbody>{logs.map((log) => <tr key={log.id}><td>{shortDate(log.date)}</td><td><b>{log.subject}</b><small className="cell-sub">{log.topic || '—'}</small></td><td><span className={`subject-tag ${log.session_type === 'Revision' ? 'revision-tag' : ''}`}>{log.session_type || 'Study'}</span></td><td>{fmt(log.hours, 2)}h</td><td>{Number(log.pyqs_correct || 0)} / {Number(log.pyqs_attempted || 0)}</td><td><span className={`accuracy-pill ${Number(log.accuracy) >= 70 ? 'good' : Number(log.accuracy) < 50 ? 'low' : ''}`}>{fmt(log.accuracy)}%</span></td>{!compact && <td className="row-actions">{onEdit && <EditButton label="daily entry" onClick={() => onEdit(log)} />}{onDelete && <button className="row-action danger" aria-label="Delete log" onClick={() => onDelete(log.id)}><Trash2 size={15} /></button>}</td>}</tr>)}</tbody></table></div>; }
function MockTable({ tests, onDelete, onEdit }) { return <div className="table-wrap"><table><thead><tr><th>Date</th><th>Subject / topic</th><th>Score</th><th>Accuracy</th><th>Time</th><th>Weak subjects</th>{(onDelete || onEdit) && <th />}</tr></thead><tbody>{tests.map((test) => <tr key={test.id}><td>{shortDate(test.date)}</td><td><b>{test.subject || 'Full syllabus'}</b><small className="cell-sub">{test.topic || '—'}</small></td><td><b>{fmt(test.score)}</b></td><td><span className="accuracy-pill">{fmt(test.accuracy)}%</span></td><td>{fmt(test.time_taken ?? test.timeTaken, 0)} min</td><td>{test.weak_subjects || test.weakSubjects || '—'}</td>{(onDelete || onEdit) && <td className="row-actions">{onEdit && <EditButton label="mock test" onClick={() => onEdit(test)} />}{onDelete && <button className="row-action danger" aria-label="Delete test" onClick={() => onDelete(test.id)}><Trash2 size={15} /></button>}</td>}</tr>)}</tbody></table></div>; }
function Field({ label, name, value, onChange, type = 'text', placeholder, required, min, max, step, options, suggestions, className = '' }) {
  const listId = useId();
  return <label className={`field ${className}`}><span>{label}</span>{options ? <select name={name} value={value} onChange={onChange} required={required}>{options.map((option) => <option key={option} value={option}>{option}</option>)}</select> : type === 'textarea' ? <textarea name={name} value={value} onChange={onChange} placeholder={placeholder} required={required} rows="4" /> : <><input type={type} name={name} value={value} onChange={onChange} placeholder={placeholder} required={required} min={min} max={max} step={step} list={suggestions?.length ? listId : undefined} />{suggestions?.length > 0 && <datalist id={listId}>{[...new Set(suggestions)].map((suggestion) => <option key={suggestion} value={suggestion} />)}</datalist>}</>}</label>;
}
function Form({ title, eyebrow, children, onSubmit, submit = 'Save entry', className = '' }) { return <div className={`panel form-panel ${className}`}><SectionTitle eyebrow={eyebrow} title={title} /><form className="entry-form" onSubmit={onSubmit}><div className="field-grid">{children}</div><button className="primary-btn form-submit"><Plus size={16} />{submit}</button></form></div>; }
function Logs({ logs, deadlines, topics, act, remove, toggle, search, setSearch }) {
  const [form, setForm] = useState(blanks.log); const [deadline, setDeadline] = useState(blanks.deadline);
  const [editingLogId, setEditingLogId] = useState(null); const [editingDeadlineId, setEditingDeadlineId] = useState(null);
  const [logSubject, setLogSubject] = useState('All subjects'); const [fromDate, setFromDate] = useState(''); const [toDate, setToDate] = useState('');
  const change = (e) => setForm((old) => ({ ...old, [e.target.name]: e.target.value }));
  const changeDeadline = (e) => setDeadline((old) => ({ ...old, [e.target.name]: e.target.value }));
  const editLog = (log) => {
    setForm({ date: log.date, subject: log.subject || '', topic: log.topic || '', hours: String(log.hours ?? ''), pyqsAttempted: String(log.pyqs_attempted ?? ''), pyqsCorrect: String(log.pyqs_correct ?? ''), difficulty: log.difficulty || 'Medium', sessionType: log.session_type || 'Study' });
    setEditingLogId(log.id);
    scrollToForm('.daily-entry-form');
  };
  const saveLog = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingLogId ? `/api/daily-logs/${editingLogId}` : '/api/daily-logs', editingLogId ? 'PUT' : 'POST', form);
      setForm(blanks.log()); setEditingLogId(null);
    }, editingLogId ? 'Daily entry updated' : 'Study session saved');
  };
  const editDeadline = (item) => {
    setDeadline({ subject: item.subject, topic: item.topic, startDate: item.start_date || '', deadline: item.deadline, notes: item.notes || '' });
    setEditingDeadlineId(item.id);
    scrollToForm('.deadline-form');
  };
  const saveDeadline = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingDeadlineId ? `/api/topic-deadlines/${editingDeadlineId}` : '/api/topic-deadlines', editingDeadlineId ? 'PUT' : 'POST', deadline);
      setDeadline(blanks.deadline()); setEditingDeadlineId(null);
    }, editingDeadlineId ? 'Topic deadline updated' : 'Topic deadline saved');
  };
  const logSubjects = [...new Set(logs.map((row) => row.subject).filter(Boolean))].sort();
  const filtered = logs.filter((row) => (logSubject === 'All subjects' || row.subject === logSubject)
    && (!search || `${row.subject} ${row.topic} ${row.date}`.toLowerCase().includes(search.toLowerCase()))
    && (!fromDate || row.date >= fromDate) && (!toDate || row.date <= toDate));
  const upcoming = [...deadlines].sort((a, b) => a.deadline.localeCompare(b.deadline));
  return <><Intro title="Turn focused time into visible progress." text="Record study sessions, track syllabus milestones, and keep your next deadlines visible." icon={Clock3} count={`${fmt(logs.reduce((sum, row) => sum + Number(row.hours || 0), 0), 2)}h`} suffix="logged" /><div className="split-layout">
    <Form title={editingLogId ? 'Edit daily entry' : 'Log a study session'} eyebrow={editingLogId ? 'UPDATE DAILY ENTRY' : 'DAILY ENTRY'} onSubmit={saveLog} submit={editingLogId ? 'Save changes' : 'Save entry'} className="daily-entry-form">
      <Field label="Study date" type="date" name="date" value={form.date} onChange={change} required /><Field label="Session type" name="sessionType" value={form.sessionType} onChange={change} options={['Study', 'Revision']} /><Field label="Subject" name="subject" value={form.subject} onChange={change} suggestions={SUBJECTS} placeholder="Choose or type a subject" required /><Field label="Topic" name="topic" value={form.topic} onChange={change} suggestions={topicSuggestions(topics, form.subject)} placeholder="Choose or type a saved topic" /><Field label="Study time (hours)" type="number" name="hours" value={form.hours} onChange={change} min="0" step="any" placeholder="e.g. 1.35" /><Field label="PYQs attempted" type="number" name="pyqsAttempted" value={form.pyqsAttempted} onChange={change} min="0" placeholder="20" /><Field label="PYQs correct" type="number" name="pyqsCorrect" value={form.pyqsCorrect} onChange={change} min="0" placeholder="15" /><Field label="Difficulty" name="difficulty" value={form.difficulty} onChange={change} options={['Easy', 'Medium', 'Hard']} />
      {editingLogId && <button type="button" className="secondary-btn" onClick={() => { setEditingLogId(null); setForm(blanks.log()); }}>Cancel editing</button>}
    </Form><div className="panel log-history"><SectionTitle eyebrow="YOUR ACTIVITY" title={`${filtered.length} study sessions`} action={<div className="search-box"><Search size={15} /><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search logs" /></div>} /><div className="record-filters"><Field label="Subject" name="logSubject" value={logSubject} onChange={(e) => setLogSubject(e.target.value)} options={['All subjects', ...logSubjects]} /><Field label="From" name="fromDate" type="date" value={fromDate} onChange={(e) => setFromDate(e.target.value)} /><Field label="To" name="toDate" type="date" value={toDate} onChange={(e) => setToDate(e.target.value)} /></div>{filtered.length ? <LogTable logs={filtered} onEdit={editLog} onDelete={(id) => remove(`/api/daily-logs/${id}`, 'Study log')} /> : <Empty title="No matching study sessions" detail="Log your first session or adjust the filters." />}</div></div>
    <section className="split-layout deadline-layout"><div className="panel"><SectionTitle eyebrow="SYLLABUS MILESTONES" title="Topic deadlines" action={<span className="count-badge">{deadlines.filter((item) => !item.completed).length} active</span>} />
      <form className="inline-form deadline-form" onSubmit={saveDeadline}><Field label="Subject" name="subject" value={deadline.subject} onChange={changeDeadline} suggestions={SUBJECTS} placeholder="Choose or type a subject" required /><Field label="Topic" name="topic" value={deadline.topic} onChange={changeDeadline} suggestions={topicSuggestions(topics, deadline.subject)} placeholder="Choose or type a topic" required /><Field label="Start date" type="date" name="startDate" value={deadline.startDate} onChange={changeDeadline} /><Field label="Target date" type="date" name="deadline" value={deadline.deadline} onChange={changeDeadline} required /><Field label="Notes" name="notes" value={deadline.notes} onChange={changeDeadline} placeholder="Milestone or revision plan" /><button className="primary-btn add-dpp"><Plus size={16} />{editingDeadlineId ? 'Save changes' : 'Add deadline'}</button>{editingDeadlineId && <button type="button" className="secondary-btn" onClick={() => { setEditingDeadlineId(null); setDeadline(blanks.deadline()); }}>Cancel editing</button>}</form>
      {upcoming.length ? <div className="todo-list deadline-list">{upcoming.map((item) => { const overdue = !item.completed && item.deadline < today(); return <div className={`todo-item deadline-item ${item.completed ? 'is-done' : ''}`} key={item.id}><button className="check-button" onClick={() => toggle(`/api/topic-deadlines/${item.id}`, item.completed)} aria-label="Toggle deadline complete"><Check size={14} /></button><div className="todo-copy"><b>{item.topic}</b><span>{item.subject}{item.notes ? ` · ${item.notes}` : ''}</span></div><div className={`deadline-dates ${overdue ? 'overdue' : ''}`}><span><small>START</small><b>{item.start_date ? shortDate(item.start_date) : 'Not set'}</b></span><span><small>TARGET</small><b>{shortDate(item.deadline)}</b></span><strong className="deadline-status">{item.completed ? 'Complete' : overdue ? 'Overdue' : 'In progress'}</strong></div><EditButton label="deadline" onClick={() => editDeadline(item)} /><button className="row-action danger" onClick={() => remove(`/api/topic-deadlines/${item.id}`, 'Topic deadline')} aria-label="Delete deadline"><Trash2 size={15} /></button></div>; })}</div> : <Empty title="No topic deadlines yet" detail="Add syllabus milestones to make your study plan more concrete." />}
    </div></section></>;
}
function Tests({ data, topics, act, remove, toggle }) {
  const [test, setTest] = useState(blanks.mock); const [entry, setEntry] = useState(blanks.practice); const [dpp, setDpp] = useState(blanks.dpp);
  const [mistake, setMistake] = useState({ mockTestId: '', questionRef: '', subject: '', topic: '', mistakeType: 'Concept gap', reason: '', correctApproach: '' });
  const [editingMockId, setEditingMockId] = useState(null); const [editingPracticeId, setEditingPracticeId] = useState(null); const [editingDppId, setEditingDppId] = useState(null);
  const [query, setQuery] = useState(''); const [subjectFilter, setSubjectFilter] = useState('All subjects'); const [fromDate, setFromDate] = useState(''); const [toDate, setToDate] = useState('');
  const onTest = (e) => setTest((old) => ({ ...old, [e.target.name]: e.target.value })); const onEntry = (e) => setEntry((old) => ({ ...old, [e.target.name]: e.target.value })); const onDpp = (e) => setDpp((old) => ({ ...old, [e.target.name]: e.target.value }));
  const onMistake = (e) => setMistake((old) => ({ ...old, [e.target.name]: e.target.value }));
  const saveMistake = (event) => {
    event.preventDefault();
    act(async () => {
      await send('/api/mock-mistakes', 'POST', mistake);
      setMistake({ mockTestId: '', questionRef: '', subject: '', topic: '', mistakeType: 'Concept gap', reason: '', correctApproach: '' });
    }, 'Mistake added to your review journal');
  };
  const savePractice = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingPracticeId ? `/api/practice-tests/${editingPracticeId}` : '/api/practice-tests', editingPracticeId ? 'PUT' : 'POST', entry);
      setEntry(blanks.practice()); setEditingPracticeId(null);
    }, editingPracticeId ? 'Test result updated' : 'Practice result saved');
  };
  const editPractice = (item) => {
    setEntry({ testType: item.test_type || 'DPP', date: item.date || today(), seriesName: item.series_name || '', testName: item.test_name || '', subject: item.subject || '', topic: item.topic || '', score: String(item.score ?? ''), maxScore: String(item.max_score ?? ''), timeTaken: String(item.time_taken ?? ''), notes: item.notes || '' });
    setEditingPracticeId(item.id);
    scrollToForm('.practice-edit-form');
  };
  const saveMock = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingMockId ? `/api/mock-tests/${editingMockId}` : '/api/mock-tests', editingMockId ? 'PUT' : 'POST', test);
      setTest(blanks.mock()); setEditingMockId(null);
    }, editingMockId ? 'Mock test updated' : 'Mock test saved');
  };
  const editMock = (item) => {
    setTest({ date: item.date || today(), subject: item.subject || '', topic: item.topic || '', score: String(item.score ?? ''), accuracy: String(item.accuracy ?? ''), timeTaken: String(item.timeTaken ?? item.time_taken ?? ''), weakSubjects: item.weakSubjects ?? item.weak_subjects ?? '', sillyMistakes: String(item.sillyMistakes ?? item.silly_mistakes ?? ''), correctAnswers: String(item.correctAnswers ?? item.correct_answers ?? ''), marksObtained: String(item.marksObtained ?? item.marks_obtained ?? ''), wrongAnswers: String(item.wrongAnswers ?? item.wrong_answers ?? ''), marksLost: String(item.marksLost ?? item.marks_lost ?? ''), questionsSkipped: String(item.questionsSkipped ?? item.questions_skipped ?? ''), timeOfCompletion: item.timeOfCompletion ?? item.time_of_completion ?? '' });
    setEditingMockId(item.id);
    scrollToForm('.mock-edit-form');
  };
  const saveDpp = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingDppId ? `/api/pending-dpps/${editingDppId}` : '/api/pending-dpps', editingDppId ? 'PUT' : 'POST', dpp);
      setDpp(blanks.dpp()); setEditingDppId(null);
    }, editingDppId ? 'DPP updated' : 'DPP added to your list');
  };
  const editDpp = (item) => {
    setDpp({ dppName: item.dpp_name || '', seriesName: item.series_name || '', subject: item.subject || 'Mixed / Full Syllabus', topic: item.topic || '', dueDate: item.due_date || '', notes: item.notes || '' });
    setEditingDppId(item.id);
    scrollToForm('.dpp-form');
  };
  const allSubjects = [...new Set([...SUBJECTS, ...data.practice.map((item) => item.subject), ...data.dpps.map((item) => item.subject)].filter(Boolean))].sort();
  const matchesFilter = (item) => (subjectFilter === 'All subjects' || item.subject === subjectFilter)
    && (!query || `${item.test_name || item.dpp_name || ''} ${item.subject || ''} ${item.series_name || ''}`.toLowerCase().includes(query.toLowerCase()))
    && (!fromDate || item.date >= fromDate) && (!toDate || item.date <= toDate);
  const filteredPractice = data.practice.filter(matchesFilter);
  const filteredMocks = data.tests.filter((item) => (subjectFilter === 'All subjects' || !item.subject || item.subject === subjectFilter)
    && (!query || `${item.subject || ''} ${item.topic || ''} ${item.weak_subjects || ''} ${item.score} ${item.date}`.toLowerCase().includes(query.toLowerCase()))
    && (!fromDate || item.date >= fromDate) && (!toDate || item.date <= toDate));
  return <><Intro title="Practice, measure, improve." text="Keep DPP assignments and full-length mock results in one place." icon={Target} count={data.tests.length + data.practice.length} suffix="tests tracked" />
    <div className="panel record-filters"><Field label="Search tests" name="query" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Test name, series, subject" /><Field label="Subject" name="subjectFilter" value={subjectFilter} onChange={(e) => setSubjectFilter(e.target.value)} options={['All subjects', ...allSubjects]} /><Field label="From" type="date" name="fromDate" value={fromDate} onChange={(e) => setFromDate(e.target.value)} /><Field label="To" type="date" name="toDate" value={toDate} onChange={(e) => setToDate(e.target.value)} /></div>
    <section className="split-layout forms-split">
    <Form title={editingPracticeId ? 'Edit DPP / test attempt' : 'Add DPP / test attempt'} eyebrow={editingPracticeId ? 'UPDATE PRACTICE RESULT' : 'PRACTICE TRACKER'} onSubmit={savePractice} submit={editingPracticeId ? 'Save changes' : 'Save result'} className="practice-edit-form">
      <Field label="Type" name="testType" value={entry.testType} onChange={onEntry} options={['DPP', 'Subject test', 'Test series', 'Other']} /><Field label="Attempt date" type="date" name="date" value={entry.date} onChange={onEntry} required /><Field label="Test name" name="testName" value={entry.testName} onChange={onEntry} suggestions={topicSuggestions(topics, entry.subject)} placeholder="e.g. DPP 12 — Trees" required /><Field label="Series / source" name="seriesName" value={entry.seriesName} onChange={onEntry} placeholder="e.g. Made Easy" /><Field label="Subject" name="subject" value={entry.subject} onChange={onEntry} suggestions={SUBJECTS} placeholder="Choose or type a subject" /><Field label="Topic" name="topic" value={entry.topic || ''} onChange={onEntry} suggestions={topicSuggestions(topics, entry.subject)} placeholder="Topic covered (optional)" /><Field label="Score" type="number" name="score" value={entry.score} onChange={onEntry} min="0" step="0.5" placeholder="18" /><Field label="Maximum score" type="number" name="maxScore" value={entry.maxScore} onChange={onEntry} min="0" step="0.5" placeholder="25" /><Field label="Time (minutes)" type="number" name="timeTaken" value={entry.timeTaken} onChange={onEntry} min="0" placeholder="45" /><Field label="Notes" name="notes" value={entry.notes} onChange={onEntry} placeholder="What to revise next?" />
      {editingPracticeId && <button type="button" className="secondary-btn" onClick={() => { setEntry(blanks.practice()); setEditingPracticeId(null); }}>Cancel editing</button>}
    </Form>
    <Form title={editingMockId ? 'Edit mock test result' : 'Add mock test result'} eyebrow={editingMockId ? 'UPDATE FULL MOCK' : 'FULL MOCK'} onSubmit={saveMock} submit={editingMockId ? 'Save changes' : 'Save result'} className="mock-edit-form">
      <Field label="Test date" type="date" name="date" value={test.date} onChange={onTest} required /><Field label="Subject" name="subject" value={test.subject} onChange={onTest} suggestions={SUBJECTS} placeholder="Full syllabus or a subject" /><Field label="Topic" name="topic" value={test.topic} onChange={onTest} suggestions={topicSuggestions(topics, test.subject)} placeholder="Choose or type a topic" /><Field label="Score" type="number" name="score" value={test.score} onChange={onTest} min="0" step="0.5" placeholder="65.5" /><Field label="Accuracy (%)" type="number" name="accuracy" value={test.accuracy} onChange={onTest} min="0" max="100" step="0.1" placeholder="72" /><Field label="Time (minutes)" type="number" name="timeTaken" value={test.timeTaken} onChange={onTest} min="0" placeholder="180" /><Field label="Time of completion" name="timeOfCompletion" value={test.timeOfCompletion} onChange={onTest} placeholder="e.g. 3:00 PM" /><Field label="Correct answers" type="number" name="correctAnswers" value={test.correctAnswers} onChange={onTest} min="0" placeholder="45" /><Field label="Wrong answers" type="number" name="wrongAnswers" value={test.wrongAnswers} onChange={onTest} min="0" placeholder="12" /><Field label="Questions skipped" type="number" name="questionsSkipped" value={test.questionsSkipped} onChange={onTest} min="0" placeholder="13" /><Field label="Silly mistakes" type="number" name="sillyMistakes" value={test.sillyMistakes} onChange={onTest} min="0" placeholder="2" /><Field label="Weak subjects" name="weakSubjects" value={test.weakSubjects} onChange={onTest} suggestions={SUBJECTS} placeholder="e.g. OS, DBMS" /><Field label="Marks obtained" type="number" name="marksObtained" value={test.marksObtained} onChange={onTest} placeholder="65.5" /><Field label="Marks lost" type="number" name="marksLost" value={test.marksLost} onChange={onTest} min="0" step="0.5" placeholder="3.5" />
      {editingMockId && <button type="button" className="secondary-btn" onClick={() => { setTest(blanks.mock()); setEditingMockId(null); }}>Cancel editing</button>}
    </Form></section>
    <section className="split-layout forms-split"><div className="panel"><SectionTitle eyebrow="TO DO" title="Pending DPPs" action={<span className="count-badge">{data.dpps.filter((item) => !item.completed).length} open</span>} />
      <form className="inline-form dpp-form" onSubmit={saveDpp}><Field label="DPP / assignment" name="dppName" value={dpp.dppName} onChange={onDpp} placeholder="e.g. DPP 08" required /><Field label="Series / source" name="seriesName" value={dpp.seriesName} onChange={onDpp} placeholder="e.g. Made Easy" /><Field label="Subject" name="subject" value={dpp.subject} onChange={onDpp} suggestions={['Mixed / Full Syllabus', ...SUBJECTS]} placeholder="Choose a subject" /><Field label="Topic" name="topic" value={dpp.topic} onChange={onDpp} suggestions={topicSuggestions(topics, dpp.subject)} placeholder="Choose or enter a topic" /><Field label="Due date" type="date" name="dueDate" value={dpp.dueDate} onChange={onDpp} /><Field label="Notes" name="notes" value={dpp.notes} onChange={onDpp} placeholder="Optional reminder" /><button className="primary-btn add-dpp"><Plus size={16} />{editingDppId ? 'Save changes' : 'Add DPP'}</button>{editingDppId && <button type="button" className="secondary-btn" onClick={() => { setDpp(blanks.dpp()); setEditingDppId(null); }}>Cancel editing</button>}</form>
      {data.dpps.length ? <div className="todo-list">{data.dpps.filter((item) => subjectFilter === 'All subjects' || item.subject === subjectFilter).filter((item) => !query || `${item.dpp_name} ${item.topic} ${item.subject} ${item.series_name}`.toLowerCase().includes(query.toLowerCase())).map((item) => <div className={`todo-item ${item.completed ? 'is-done' : ''}`} key={item.id}><button className="check-button" onClick={() => toggle(`/api/pending-dpps/${item.id}`, item.completed)} aria-label="Toggle complete"><Check size={14} /></button><div className="todo-copy"><b>{item.dpp_name}{item.topic ? ` · ${item.topic}` : ''}</b><span>{item.subject || item.series_name || 'Mixed syllabus'}{item.due_date ? ` · Due ${shortDate(item.due_date)}` : ''}</span></div><EditButton label="DPP" onClick={() => editDpp(item)} /><button className="row-action danger" onClick={() => remove(`/api/pending-dpps/${item.id}`, 'DPP')} aria-label="Delete DPP"><Trash2 size={15} /></button></div>)}</div> : <Empty title="Nothing on your DPP list" detail="Add an assignment above to stay on track." />}</div>
      <div className="panel"><SectionTitle eyebrow="PRACTICE HISTORY" title="DPP & test attempts" />{filteredPractice.length ? <div className="table-wrap"><table><thead><tr><th>Date</th><th>Test</th><th>Score</th><th>Accuracy</th><th /></tr></thead><tbody>{filteredPractice.map((row) => <tr key={row.id}><td>{shortDate(row.date)}</td><td><b>{row.test_name}</b><small className="cell-sub">{row.test_type} · {row.subject || row.series_name || '—'}</small></td><td>{fmt(row.score)} / {fmt(row.max_score)}</td><td>{fmt(row.accuracy)}%</td><td className="row-actions"><EditButton label="practice result" onClick={() => editPractice(row)} /><button className="row-action danger" onClick={() => remove(`/api/practice-tests/${row.id}`, 'Practice test')} aria-label="Delete result"><Trash2 size={15} /></button></td></tr>)}</tbody></table></div> : <Empty title="No matching practice results" detail="Record a result or adjust your filters." />}</div></section>
    <div className="panel"><SectionTitle eyebrow="FULL LENGTH" title="Mock test history" />{filteredMocks.length ? <MockTable tests={filteredMocks} onEdit={editMock} onDelete={(id) => remove(`/api/mock-tests/${id}`, 'Mock test')} /> : <Empty title="No matching mock tests" detail="Add a result or adjust your filters." />}</div>
    <section className="panel mistake-journal">
      <SectionTitle eyebrow="LEARN FROM EVERY ATTEMPT" title="Mock-test mistake journal" action={<span className="count-badge">{data.mockMistakes.length} notes</span>} />
      {data.tests.length ? <form className="mistake-form" onSubmit={saveMistake}>
        <label className="field"><span>Mock test</span><select name="mockTestId" value={mistake.mockTestId} onChange={onMistake} required><option value="">Select a saved mock</option>{data.tests.map((item) => <option value={item.id} key={item.id}>{shortDate(item.date)} · {item.subject || 'Full syllabus'} · {fmt(item.score)} marks</option>)}</select></label>
        <Field label="Question / reference" name="questionRef" value={mistake.questionRef} onChange={onMistake} placeholder="e.g. Q. 24" />
        <Field label="Subject" name="subject" value={mistake.subject} onChange={onMistake} suggestions={SUBJECTS} placeholder="Choose a subject" required />
        <Field label="Concept / topic" name="topic" value={mistake.topic} onChange={onMistake} suggestions={topicSuggestions(topics, mistake.subject)} placeholder="Choose or enter a topic" required />
        <Field label="Mistake type" name="mistakeType" value={mistake.mistakeType} onChange={onMistake} options={['Concept gap', 'Calculation error', 'Misread question', 'Time pressure', 'Forgot formula', 'Guess / strategy']} required />
        <label className="field"><span>Why did I miss it?</span><textarea name="reason" value={mistake.reason} onChange={onMistake} rows="2" placeholder="Capture the reason so you can avoid repeating it." /></label>
        <label className="field"><span>Correct approach</span><textarea name="correctApproach" value={mistake.correctApproach} onChange={onMistake} rows="2" placeholder="Write the key idea or steps to remember." /></label>
        <button className="primary-btn"><Plus size={15} />Save mistake</button>
      </form> : <Empty title="Add a mock test first" detail="Your journal entries will be linked to the mock test they came from." />}
      {data.mockMistakes.length ? <div className="mistake-list">{data.mockMistakes.map((item) => <article className="mistake-card" key={item.id}>
        <div className="mistake-card-top"><div><span className="mistake-type">{item.mistake_type}</span><h4>{item.topic}{item.question_ref ? ` · ${item.question_ref}` : ''}</h4><small>{item.subject} · Mock on {shortDate(item.test_date)}</small></div><button className="row-action danger" type="button" aria-label="Delete mistake" onClick={() => remove(`/api/mock-mistakes/${item.id}`, 'Mistake')}><Trash2 size={15} /></button></div>
        {item.reason && <p><b>Why missed:</b> {item.reason}</p>}{item.correct_approach && <p><b>Remember:</b> {item.correct_approach}</p>}
        <button className="secondary-btn mistake-task-button" type="button" onClick={() => act(() => api(`/api/mock-mistakes/${item.id}/create-task`, { method: 'POST' }), 'Revision task added to Pending DPPs')}><Check size={14} />{item.revision_task_id ? 'Revision task created' : 'Create revision task'}</button>
      </article>)}</div> : <Empty title="No mistakes captured yet" detail="Save a mock-test mistake above to turn it into a learning action." />}
    </section>
  </>;
}
function Planner({ events, mockSchedules, topics, act, remove, toggle, setError }) {
  const [form, setForm] = useState(blanks.event); const [mockForm, setMockForm] = useState(blanks.mockSchedule); const [editingMockId, setEditingMockId] = useState(null);
  const [selectedDate, setSelectedDate] = useState(today());
  const [visibleMonth, setVisibleMonth] = useState(() => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), 1); });
  const [editingId, setEditingId] = useState(null); const [subjectFilter, setSubjectFilter] = useState('All subjects'); const [selectedEvent, setSelectedEvent] = useState(null);
  const change = (e) => setForm((old) => ({ ...old, [e.target.name]: e.target.value }));
  const filteredEvents = events.filter((event) => subjectFilter === 'All subjects' || event.subject === subjectFilter);
  const dayEvents = filteredEvents.filter((event) => event.event_date === selectedDate).sort((a, b) => (a.start_time || '').localeCompare(b.start_time || '') || Number(a.priority) - Number(b.priority));
  const monthName = visibleMonth.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  const first = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth(), 1);
  const gridStart = new Date(first.getFullYear(), first.getMonth(), first.getDate() - ((first.getDay() + 6) % 7));
  const mockItems = mockSchedules.map((item) => ({
    ...item,
    eventDate: item.event_date,
    topic: item.name,
    subject: item.subject || 'Full syllabus',
    hours: Number(item.duration_minutes || 180) / 60,
    start_time: item.start_time,
    end_time: item.end_time,
    completed: item.status === 'Completed',
    isMock: true,
  }));
  const days = Array.from({ length: 42 }, (_, i) => {
    const date = new Date(gridStart.getFullYear(), gridStart.getMonth(), gridStart.getDate() + i);
    const iso = toISODate(date);
    const studyItems = filteredEvents.filter((event) => event.event_date === iso);
    const scheduledMocks = mockItems.filter((item) => item.event_date === iso);
    return { date, iso, inMonth: date.getMonth() === visibleMonth.getMonth(), items: [...studyItems, ...scheduledMocks] };
  });
  const moveMonth = (amount) => setVisibleMonth((month) => new Date(month.getFullYear(), month.getMonth() + amount, 1));
  const changeMock = (event) => setMockForm((old) => ({ ...old, [event.target.name]: event.target.value }));
  const saveMockSchedule = (event) => {
    event.preventDefault();
    act(async () => {
      await send(editingMockId ? `/api/mock-schedules/${editingMockId}` : '/api/mock-schedules', editingMockId ? 'PUT' : 'POST', mockForm);
      setMockForm(blanks.mockSchedule());
      setEditingMockId(null);
    }, editingMockId ? 'Mock calendar event updated' : 'Mock calendar event scheduled');
  };
  const editMockSchedule = (item) => {
    setEditingMockId(item.id);
    setMockForm({
      name: item.name || '',
      eventDate: item.event_date || today(),
      subject: item.subject || 'Full syllabus',
      startTime: item.start_time || '',
      endTime: item.end_time || '',
      durationMinutes: String(item.duration_minutes || 180),
      notes: item.notes || '',
    });
  };
  const editEvent = (event) => {
    setSelectedEvent(event);
    setSelectedDate(event.event_date);
    setEditingId(event.id);
    setForm({ eventDate: event.event_date, sessionType: event.session_type || (event.source_review_id ? 'Revision' : 'Study'), subject: event.subject, topic: event.topic || '', hours: String(event.hours || ''), startTime: event.start_time || '', endTime: event.end_time || '', priority: String(event.priority || 2), note: event.note || '', linkUrl: event.link_url || '' });
  };
  const saveEvent = (event) => {
    event.preventDefault();
    if (Boolean(form.startTime) !== Boolean(form.endTime)) {
      setError('Enter both a start time and an end time for the planner slot.');
      return;
    }
    if (form.startTime && form.endTime <= form.startTime) {
      setError('The planner slot end time must be after its start time.');
      return;
    }
    act(async () => {
      await send(editingId ? `/api/planner-events/${editingId}` : '/api/planner-events', editingId ? 'PUT' : 'POST', form);
      setForm({ ...blanks.event(), eventDate: selectedDate });
      setEditingId(null);
      setSelectedEvent(null);
    }, editingId ? 'Planner session updated' : 'Planner event added');
  };
  return <><Intro title="Make space for the work that matters." text="Plan sessions with a realistic time estimate. Marking one complete automatically adds it to your daily study activity." icon={CalendarDays} count={events.filter((event) => !event.completed).length} suffix="sessions to do" />
    <div className="panel planner-filter"><Field label="Show subject" name="subjectFilter" value={subjectFilter} onChange={(event) => setSubjectFilter(event.target.value)} options={['All subjects', ...new Set(events.map((item) => item.subject).filter(Boolean))]} /></div>
    <section className="panel mock-calendar-panel">
      <SectionTitle eyebrow="SPECIAL CALENDAR" title="Mock test calendar" action={<span className="count-badge">{mockSchedules.filter((item) => item.status !== 'Completed').length} upcoming</span>} />
      <form className="inline-form mock-schedule-form" onSubmit={saveMockSchedule}>
        <Field label="Mock name" name="name" value={mockForm.name} onChange={changeMock} placeholder="e.g. GATE Mock 04" required />
        <Field label="Mock date" name="eventDate" type="date" value={mockForm.eventDate} onChange={changeMock} required />
        <Field label="Subject" name="subject" value={mockForm.subject} onChange={changeMock} suggestions={['Full syllabus', ...SUBJECTS]} placeholder="Full syllabus" />
        <Field label="Start time" name="startTime" type="time" value={mockForm.startTime} onChange={changeMock} />
        <Field label="End time" name="endTime" type="time" value={mockForm.endTime} onChange={changeMock} />
        <Field label="Duration (minutes)" name="durationMinutes" type="number" min="1" max="1440" value={mockForm.durationMinutes} onChange={changeMock} />
        <Field label="Notes" name="notes" value={mockForm.notes} onChange={changeMock} placeholder="Source, attempt goal, or reminder" />
        <button className="primary-btn add-dpp"><Plus size={16} />{editingMockId ? 'Save mock' : 'Schedule mock'}</button>
        {editingMockId && <button type="button" className="secondary-btn" onClick={() => { setEditingMockId(null); setMockForm(blanks.mockSchedule()); }}>Cancel</button>}
      </form>
      {mockSchedules.length ? <div className="todo-list mock-schedule-list">{[...mockSchedules].sort((a, b) => `${a.event_date}${a.start_time}`.localeCompare(`${b.event_date}${b.start_time}`)).map((item) => {
        const overdue = item.status === 'Scheduled' && item.event_date < today();
        return <div className={`todo-item mock-schedule-item ${item.status === 'Completed' ? 'is-done' : ''}`} key={item.id}>
          <button className="check-button" type="button" onClick={() => act(() => send(`/api/mock-schedules/${item.id}`, 'PATCH', { status: item.status === 'Completed' ? 'Scheduled' : 'Completed' }), item.status === 'Completed' ? 'Mock moved back to scheduled' : 'Mock marked complete')} aria-label="Toggle mock complete"><Check size={14} /></button>
          <div className="todo-copy"><b>{item.name}</b><span>{shortDate(item.event_date)} · {item.subject || 'Full syllabus'}{item.start_time && item.end_time ? ` · ${formatTime(item.start_time)} – ${formatTime(item.end_time)}` : ''}{item.notes ? ` · ${item.notes}` : ''}</span></div>
          <strong className={`deadline-status ${overdue ? 'overdue' : ''}`}>{overdue ? 'Overdue' : item.status}</strong>
          <EditButton label="mock calendar event" onClick={() => editMockSchedule(item)} />
          <button className="row-action danger" type="button" onClick={() => remove(`/api/mock-schedules/${item.id}`, 'Mock calendar event')} aria-label="Delete mock calendar event"><Trash2 size={15} /></button>
        </div>;
      })}</div> : <Empty title="No mock tests scheduled" detail="Schedule a full-length mock above to make it visible in the calendar." />}
    </section>
    <div className="calendar-layout">
    <div className="panel month-panel"><div className="month-toolbar"><div><p className="eyebrow">YOUR STUDY MONTH</p><h2>{monthName}</h2></div><div className="month-actions"><button className="secondary-btn" onClick={() => { const d = new Date(); setVisibleMonth(new Date(d.getFullYear(), d.getMonth(), 1)); setSelectedDate(today()); setSelectedEvent(null); }}><CalendarDays size={15} />Today</button><button className="icon-btn" onClick={() => moveMonth(-1)} aria-label="Previous month"><ChevronLeft size={17} /></button><button className="icon-btn" onClick={() => moveMonth(1)} aria-label="Next month"><ChevronRight size={17} /></button></div></div>
      <div className="month-grid month-weekdays">{['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day) => <div key={day}>{day}</div>)}</div><div className="month-grid">{days.map(({ date, iso, inMonth, items }) => <button key={iso} className={`month-day ${inMonth ? '' : 'outside-month'} ${selectedDate === iso ? 'selected' : ''} ${iso === today() ? 'is-today' : ''}`} onClick={() => { setSelectedDate(iso); setSelectedEvent(null); setForm((old) => ({ ...old, eventDate: iso })); setMockForm((old) => ({ ...old, eventDate: iso })); }}><span className="month-day-number">{date.getDate()}</span>{items.slice(0, 2).map((item) => <span key={`${item.isMock ? 'mock' : 'plan'}-${item.id}`} className={`month-event ${item.completed ? 'event-done' : ''} ${(item.source_review_id || item.session_type === 'Revision') ? 'revision-event' : ''} ${item.isMock ? 'mock-event' : ''}`}>{item.isMock ? 'Mock: ' : (item.source_review_id || item.session_type === 'Revision') ? 'Revision: ' : 'Study: '}{item.start_time ? `${formatTime(item.start_time)} · ` : ''}{item.topic || item.subject}</span>)}{items.length > 2 && <small className="more-events">+{items.length - 2} more</small>}</button>)}</div>
      <div className="selected-day-heading"><div className="calendar-date-icon"><CalendarDays size={19} /></div><div><b>{shortDate(selectedDate)}</b><span>{dayEvents.length} planned {dayEvents.length === 1 ? 'session' : 'sessions'} · click a block for full details</span></div></div>{dayEvents.length ? <div className="event-list">{dayEvents.map((event) => <PlannerEvent key={event.id} event={event} toggle={toggle} remove={remove} onSelect={() => setSelectedEvent(event)} onEdit={() => editEvent(event)} />)}</div> : <Empty title="A little breathing room" detail="No sessions planned for this day. Add one in the form to the right." />}
      {selectedEvent && <article className="selected-event-detail"><div><span>PLANNER SESSION DETAILS</span><strong>{selectedEvent.topic || selectedEvent.subject}</strong></div><dl><div><dt>Session type</dt><dd>{selectedEvent.session_type || (selectedEvent.source_review_id ? 'Revision' : 'Study')}</dd></div><div><dt>Subject</dt><dd>{selectedEvent.subject}</dd></div><div><dt>Date</dt><dd>{shortDate(selectedEvent.event_date)}</dd></div><div><dt>Time slot</dt><dd>{selectedEvent.start_time && selectedEvent.end_time ? `${formatTime(selectedEvent.start_time)} – ${formatTime(selectedEvent.end_time)}` : 'Not set'}</dd></div><div><dt>Estimated time</dt><dd>{fmt(selectedEvent.hours)} hours</dd></div><div><dt>Status</dt><dd>{selectedEvent.completed ? 'Completed and added to daily entry' : 'Planned'}</dd></div></dl>{selectedEvent.note && <p>{selectedEvent.note}</p>}{selectedEvent.link_url && <a className="agenda-resource-link" href={selectedEvent.link_url} target="_blank" rel="noopener noreferrer"><Link2 size={14} />Open study link</a>}<button className="secondary-btn" type="button" onClick={() => editEvent(selectedEvent)}>Edit this session</button></article>}
    </div>
    <Form title={editingId ? 'Update calendar session' : 'Plan a calendar session'} eyebrow={editingId ? 'EDIT CALENDAR BLOCK' : 'ADD TO CALENDAR'} onSubmit={saveEvent} submit={editingId ? 'Save changes' : 'Add to planner'}><Field label="Date" name="eventDate" type="date" value={form.eventDate} onChange={change} required /><Field label="Session type" name="sessionType" value={form.sessionType} onChange={change} options={['Study', 'Revision']} /><Field label="Subject" name="subject" value={form.subject} onChange={change} suggestions={SUBJECTS} placeholder="Choose or type a subject" required /><Field label="Topic" name="topic" value={form.topic} onChange={change} suggestions={topicSuggestions(topics, form.subject)} placeholder="Choose or type a topic" /><Field label="Start time (optional)" name="startTime" type="time" value={form.startTime} onChange={change} required={Boolean(form.endTime)} /><Field label="End time (optional)" name="endTime" type="time" value={form.endTime} onChange={change} required={Boolean(form.startTime)} /><Field label="Estimated study time (hours)" name="hours" type="number" value={form.hours} onChange={change} min="0" step="0.25" placeholder="e.g. 1.5" required /><Field label="Priority" name="priority" value={form.priority} onChange={change} options={['1', '2', '3']} /><Field label="Study link (optional)" name="linkUrl" type="url" value={form.linkUrl} onChange={change} placeholder="https://..." /><Field label="Note" name="note" value={form.note} onChange={change} placeholder="What will success look like?" />{editingId && <button className="secondary-btn" type="button" onClick={() => { setEditingId(null); setSelectedEvent(null); setForm({ ...blanks.event(), eventDate: selectedDate }); }}>Cancel editing</button>}</Form>
  </div></>;
}
function PlannerEvent({ event, toggle, remove, onSelect, onEdit }) { const sessionType = event.session_type || (event.source_review_id ? 'Revision' : 'Study'); return <div className={`planner-event ${event.completed ? 'is-done' : ''}`}><button className="check-button" onClick={() => toggle(`/api/planner-events/${event.id}`, event.completed)} aria-label="Toggle complete"><Check size={14} /></button><button className="event-details" onClick={onSelect}><b>{sessionType} · {event.subject} <span className={`priority priority-${event.priority}`}>P{event.priority}</span></b><span>{event.start_time && event.end_time ? `${formatTime(event.start_time)} – ${formatTime(event.end_time)} · ` : ''}{event.topic || `${sessionType} session`} · {fmt(event.hours)}h estimated</span></button><button className="row-action" onClick={onEdit} aria-label="Edit planner session"><FileText size={15} /></button><button className="row-action danger" onClick={() => remove(`/api/planner-events/${event.id}`, 'Planner event')} aria-label="Delete event"><Trash2 size={15} /></button></div>; }
function Notes({ notes, topics, act, remove, search, setSearch }) {
  const [form, setForm] = useState(blanks.note); const [editingId, setEditingId] = useState(null);
  const change = (e) => setForm((old) => ({ ...old, [e.target.name]: e.target.value }));
  const filtered = notes.filter((note) => `${note.subject} ${note.topic} ${note.notes}`.toLowerCase().includes(search.toLowerCase()));
  const edit = (note) => { setForm({ subject: note.subject, topic: note.topic, notes: note.notes || '', youtubeLinks: (note.youtubeLinks || []).join('\n'), resourceLinks: (note.resourceLinks || []).join('\n') }); setEditingId(note.id); window.scrollTo({ top: 0, behavior: 'smooth' }); };
  const save = (e) => { e.preventDefault(); const payload = { ...form, youtubeLinks: form.youtubeLinks.split('\n').map((v) => v.trim()).filter(Boolean), resourceLinks: form.resourceLinks.split('\n').map((v) => v.trim()).filter(Boolean) }; act(async () => { await send(editingId ? `/api/notes/${editingId}` : '/api/notes', editingId ? 'PUT' : 'POST', payload); setForm(blanks.note()); setEditingId(null); }, editingId ? 'Note updated in your library' : 'Note saved to your library'); };
  return <><Intro title="Your personal knowledge base." text="Save concise revision notes and keep useful learning links close by." icon={BookOpen} count={notes.length} suffix="saved notes" /><div className="split-layout">
    <Form title={editingId ? 'Edit topic note' : 'Save a topic note'} eyebrow="REVISION LIBRARY" onSubmit={save} submit={editingId ? 'Update note' : 'Save note'}><Field label="Subject" name="subject" value={form.subject} onChange={change} suggestions={SUBJECTS} placeholder="Choose or type a subject" required /><Field label="Topic" name="topic" value={form.topic} onChange={change} suggestions={topicSuggestions(topics, form.subject)} placeholder="Choose or type a topic" required /><Field label="Your notes" name="notes" value={form.notes} onChange={change} type="textarea" placeholder="Key ideas, formulas, common pitfalls…" className="full-span" /><Field label="Video links (one per line)" name="youtubeLinks" value={form.youtubeLinks} onChange={change} placeholder="https://youtube.com/..." className="full-span" /><Field label="Other resources (one per line)" name="resourceLinks" value={form.resourceLinks} onChange={change} placeholder="https://..." className="full-span" />{editingId && <button type="button" className="secondary-btn" onClick={() => { setForm(blanks.note()); setEditingId(null); }}><X size={15} /> Cancel editing</button>}</Form>
    <div className="panel notes-library"><SectionTitle eyebrow="YOUR LIBRARY" title={`${filtered.length} saved topics`} action={<div className="search-box"><Search size={15} /><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Find a topic" /></div>} />{filtered.length ? <div className="note-grid">{filtered.map((note) => <article className="note-card" key={note.id}><div className="note-card-top"><span className="subject-tag">{note.subject}</span><div><button className="row-action" onClick={() => edit(note)} aria-label="Edit note"><FileText size={15} /></button><button className="row-action danger" onClick={() => remove(`/api/notes/${note.id}`, 'Note')} aria-label="Delete note"><Trash2 size={15} /></button></div></div><h3>{note.topic}</h3><p>{note.notes || 'Links and resources for this topic.'}</p><div className="note-links">{[...(note.youtubeLinks || []), ...(note.resourceLinks || [])].map((url, index) => <a key={`${note.id}-${index}`} href={url} target="_blank" rel="noreferrer"><Link2 size={13} />{linkLabel(url)}</a>)}</div><div className="note-updated">Updated {shortDate((note.updated_date || '').slice(0, 10))}</div></article>)}</div> : <Empty title="Your topic library is ready" detail="Save notes, formulas, and revision links using the form." />}</div>
  </div></>;
}
function linkLabel(url) { try { return new URL(url).hostname.replace(/^www\./, ''); } catch { return 'Open resource'; } }
function Insights({ reports = {}, logs, tests, practice }) {
  const subjects = reports.subjectSummary || [];
  const summary = reports.summary || {};
  const last30 = Array.from({ length: 30 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() - (29 - i)); const date = toISODate(d); const day = logs.filter((row) => row.date === date); const attempted = day.reduce((sum, row) => sum + Number(row.pyqs_attempted || 0), 0); const correct = day.reduce((sum, row) => sum + Number(row.pyqs_correct || 0), 0); return { date, label: d.toLocaleDateString('en-US', { day: 'numeric', month: 'short' }), hours: Number(day.reduce((sum, row) => sum + Number(row.hours || 0), 0).toFixed(1)), accuracy: attempted ? Number((correct / attempted * 100).toFixed(1)) : null }; });
  const lowAccuracy = subjects.filter((item) => item.attempted > 0).sort((a, b) => a.accuracy - b.accuracy)[0];
  const highHours = [...subjects].sort((a, b) => b.hours - a.hours)[0];
  const combinedTests = [...tests.map((item) => Number(item.accuracy || 0)), ...practice.map((item) => Number(item.accuracy || 0))];
  const testAverage = combinedTests.length ? combinedTests.reduce((sum, value) => sum + value, 0) / combinedTests.length : 0;
  return <><Intro title="See the patterns behind your progress." text="Turn your study logs and test results into a clearer view of what to keep doing and what to revisit." icon={Activity} count={`${subjects.length}`} suffix="subjects tracked" /><section className="stats-grid report-stats"><StatCard icon={Clock3} label="Study log hours" value={`${fmt(summary.studyHours)}h`} note="Daily entries & planner" tone="violet" /><StatCard icon={Play} label="Focus timer hours" value={`${fmt(summary.focusHours, 2)}h`} note={`${summary.focusSessions || 0} saved sessions`} tone="cyan" /><StatCard icon={BookOpen} label="Questions solved" value={summary.questions || 0} note="PYQs logged" tone="cyan" /><StatCard icon={Target} label="PYQ accuracy" value={`${fmt(summary.averageAccuracy)}%`} note="Question weighted" tone="green" /><StatCard icon={Trophy} label="Test accuracy" value={`${fmt(testAverage)}%`} note={`${combinedTests.length} tests`} tone="amber" /></section>
    <section className="content-grid"><div className="panel"><SectionTitle eyebrow="LAST 30 DAYS" title="Study rhythm & accuracy" action={<span className="chart-chip"><span /> Hours studied</span>} />{logs.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={last30} margin={{ top: 12, right: 8, bottom: 0, left: -16 }}><defs><linearGradient id="insightHours" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7668f5" stopOpacity={0.2} /><stop offset="95%" stopColor="#7668f5" stopOpacity={0} /></linearGradient></defs><CartesianGrid vertical={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis dataKey="label" axisLine={false} tickLine={false} interval={4} tick={{ fill: '#8c93a5', fontSize: 11 }} /><YAxis axisLine={false} tickLine={false} tick={{ fill: '#9da3b2', fontSize: 11 }} /><Tooltip contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12 }} /><Area type="monotone" dataKey="hours" name="Study hours" stroke="#7668f5" strokeWidth={2.3} fill="url(#insightHours)" /></AreaChart></ResponsiveContainer></div> : <Empty title="Your study rhythm will appear here" detail="Log sessions to see your month take shape." />}</div>
    <div className="panel"><SectionTitle eyebrow="SUBJECT COMPARISON" title="Study log hours by subject" />{subjects.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><BarChart data={subjects} layout="vertical" margin={{ top: 4, right: 12, bottom: 0, left: 8 }}><CartesianGrid horizontal={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: '#9da3b2', fontSize: 11 }} /><YAxis dataKey="subject" type="category" width={105} axisLine={false} tickLine={false} tick={{ fill: '#5a6275', fontSize: 11 }} /><Tooltip formatter={(value) => [`${value}h`, 'Study log time']} contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12 }} /><Bar dataKey="hours" fill="#7768ec" radius={[0, 6, 6, 0]} maxBarSize={22} /></BarChart></ResponsiveContainer></div> : <Empty title="No subject data yet" detail="Add daily entries to build your comparison." />}</div></section>
    <section className="split-layout"><div className="panel"><SectionTitle eyebrow="ACCURACY ANALYSIS" title="Practice by subject" />{subjects.length ? <div className="table-wrap"><table><thead><tr><th>Subject</th><th>Questions</th><th>Correct</th><th>Accuracy</th><th>Study log hours</th><th>Focus timer hours</th></tr></thead><tbody>{subjects.map((item) => <tr key={item.subject}><td><b>{item.subject}</b></td><td>{item.attempted}</td><td>{item.correct}</td><td><span className={`accuracy-pill ${item.accuracy >= 70 ? 'good' : item.accuracy < 50 ? 'low' : ''}`}>{fmt(item.accuracy)}%</span></td><td>{fmt(item.hours)}h</td><td>{fmt(item.focusHours, 2)}h</td></tr>)}</tbody></table></div> : <Empty title="No accuracy data yet" detail="Record PYQ attempts to compare subjects." />}</div>
      <div className="panel insight-takeaways"><SectionTitle eyebrow="WHAT THE DATA SAYS" title="Your study signals" />{subjects.length ? <div className="signal-list">{lowAccuracy && <div className="signal-card signal-warm"><span>FOCUS NEXT</span><b>{lowAccuracy.subject} is your lowest accuracy area</b><p>{fmt(lowAccuracy.accuracy)}% across {lowAccuracy.attempted} questions. Try a short concept review, then revisit missed PYQs.</p></div>}{highHours && <div className="signal-card signal-cool"><span>CONSISTENCY</span><b>{highHours.subject} gets the most study time</b><p>{fmt(highHours.hours)} hours across {highHours.sessions} sessions. Keep the rhythm while rotating in weaker subjects.</p></div>}<div className="signal-card"><span>TEST PRACTICE</span><b>{combinedTests.length ? `${fmt(testAverage)}% average recorded test accuracy` : 'Add a test result to start comparing'}</b><p>{combinedTests.length ? 'Use test review notes to turn mistakes into targeted revision.' : 'DPPs and mocks add another useful view beside daily PYQ accuracy.'}</p></div></div> : <Empty title="Insights are getting ready" detail="A few study entries with questions attempted will reveal useful patterns." />}</div></section></>;
}
function TopicAnalysis({ topics }) {
  const [subject, setSubject] = useState('All subjects');
  const [query, setQuery] = useState('');
  const subjects = [...new Set(topics.map((item) => item.subject).filter(Boolean))].sort();
  const filtered = topics.filter((item) => (subject === 'All subjects' || item.subject === subject)
    && (!query || `${item.topic} ${item.subject}`.toLowerCase().includes(query.toLowerCase())));
  const chartData = [...filtered].sort((a, b) => (b.logHours + b.focusHours) - (a.logHours + a.focusHours)).slice(0, 10);
  return <><Intro title="Get a focused view of each topic." text="Compare daily-log time and focus timer time separately, alongside questions practiced and test performance." icon={Target} count={filtered.length} suffix="topics analyzed" />
    <div className="panel record-filters"><Field label="Subject" name="subject" value={subject} onChange={(event) => setSubject(event.target.value)} options={['All subjects', ...subjects]} /><Field label="Find topic" name="query" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search topics" /></div>
    <section className="content-grid"><div className="panel"><SectionTitle eyebrow="TOPIC COMPARISON" title="Hours by topic" action={<div className="chart-legend"><span className="log-legend">Study logs</span><span className="focus-legend">Focus timer</span></div>} />{chartData.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><BarChart data={chartData} layout="vertical" margin={{ top: 2, right: 16, bottom: 0, left: 12 }}><CartesianGrid horizontal={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: '#9da3b2', fontSize: 11 }} /><YAxis dataKey="topic" type="category" width={150} axisLine={false} tickLine={false} tick={{ fill: '#5a6275', fontSize: 10 }} /><Tooltip formatter={(value) => [`${value}h`]} contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12 }} /><Bar dataKey="logHours" name="Study log hours" fill="#7668f5" radius={[0, 6, 6, 0]} maxBarSize={18} /><Bar dataKey="focusHours" name="Focus timer hours" fill="#31ad91" radius={[0, 6, 6, 0]} maxBarSize={18} /></BarChart></ResponsiveContainer></div> : <Empty title="No topic history yet" detail="Use a saved topic in daily entries, tests, or your focus timer to build the analysis." />}</div>
      <div className="panel"><SectionTitle eyebrow="HOW TO USE THIS VIEW" title="Topic signals" /><div className="signal-list"><div className="signal-card signal-cool"><span>STUDY TIME</span><b>Keep study logs and timers distinct</b><p>Planner completions contribute to daily logs. Completed focus timers are stored and analyzed separately.</p></div><div className="signal-card signal-warm"><span>ACCURACY</span><b>Use PYQs to measure mastery</b><p>Accuracy is based on your correct and attempted questions; topics without PYQ attempts are not assigned a misleading score.</p></div><div className="signal-card"><span>TEST RESULTS</span><b>Record test topics explicitly</b><p>Topic-tagged DPPs, subject tests, and mocks contribute average test accuracy and score in the breakdown.</p></div></div></div></section>
    <div className="panel"><SectionTitle eyebrow="INDIVIDUAL TOPIC BREAKDOWN" title={`${filtered.length} topic records`} />{filtered.length ? <div className="table-wrap"><table><thead><tr><th>Subject</th><th>Topic</th><th>Study log hours</th><th>Focus timer hours</th><th>Log sessions</th><th>Focus sessions</th><th>PYQs</th><th>Accuracy</th><th>Tests</th><th>Avg test accuracy</th><th>Avg score</th></tr></thead><tbody>{filtered.map((item) => <tr key={`${item.subject}-${item.topic}`}><td><b>{item.subject}</b></td><td>{item.topic}</td><td>{fmt(item.logHours)}h</td><td>{fmt(item.focusHours, 2)}h</td><td>{item.sessions}</td><td>{item.focusSessions}</td><td>{item.correct} / {item.attempted}</td><td>{item.attempted ? <span className={`accuracy-pill ${item.accuracy >= 70 ? 'good' : item.accuracy < 50 ? 'low' : ''}`}>{fmt(item.accuracy)}%</span> : '—'}</td><td>{item.tests}</td><td>{item.tests ? `${fmt(item.averageTestAccuracy)}%` : '—'}</td><td>{item.tests ? fmt(item.averageTestScore) : '—'}</td></tr>)}</tbody></table></div> : <Empty title="No matching topic data" detail="Choose another subject or search term." />}</div>
  </>;
}
function GlobalSearch({ data, navigate }) {
  const [query, setQuery] = useState(''); const [kind, setKind] = useState('All items'); const [from, setFrom] = useState(''); const [to, setTo] = useState('');
  const items = [
    ...data.logs.map((row) => ({ type: 'Study log', date: row.date, title: row.topic || row.subject, subtitle: `${row.subject} ? ${fmt(row.hours)} hours ? ${row.pyqs_correct || 0}/${row.pyqs_attempted || 0} PYQs`, text: `${row.subject} ${row.topic} ${row.date} ${row.difficulty}`, page: 'logs' })),
    ...data.tests.map((row) => ({ type: 'Mock test', date: row.date, title: 'Full mock test', subtitle: `${fmt(row.score)} marks ? ${fmt(row.accuracy)}% accuracy`, text: `${row.weak_subjects || ''} ${row.date} ${row.score}`, page: 'tests' })),
    ...data.practice.map((row) => ({ type: row.test_type || 'Practice test', date: row.date, title: row.test_name, subtitle: `${row.subject || row.series_name || 'Practice'} ? ${fmt(row.score)} / ${fmt(row.max_score)} ? ${fmt(row.accuracy)}%`, text: `${row.test_name} ${row.subject} ${row.series_name} ${row.notes} ${row.date}`, page: 'tests' })),
    ...data.notes.map((row) => ({ type: 'Note', date: (row.updated_date || row.created_date || '').slice(0, 10), title: row.topic, subtitle: `${row.subject} ? ${row.notes || 'Saved revision note'}`, text: `${row.subject} ${row.topic} ${row.notes} ${(row.youtubeLinks || []).join(' ')} ${(row.resourceLinks || []).join(' ')}`, page: 'notes' })),
    ...data.dpps.map((row) => ({ type: 'DPP deadline', date: row.due_date, title: row.dpp_name, subtitle: `${row.subject || 'Mixed syllabus'} ? ${row.completed ? 'Complete' : 'To do'}`, text: `${row.dpp_name} ${row.subject} ${row.series_name} ${row.notes}`, page: 'tests' })),
    ...data.events.map((row) => ({ type: 'Planner session', date: row.event_date, title: row.topic || row.subject, subtitle: `${row.subject} ? ${fmt(row.hours)} planned hours`, text: `${row.subject} ${row.topic} ${row.note} ${row.event_date}`, page: 'planner' })),
    ...data.deadlines.map((row) => ({ type: 'Topic deadline', date: row.deadline, title: row.topic, subtitle: `${row.subject} ? ${row.completed ? 'Complete' : 'Target date'}`, text: `${row.subject} ${row.topic} ${row.notes} ${row.deadline}`, page: 'logs' })),
  ];
  const filtered = items.filter((item) => (kind === 'All items' || item.type === kind || (kind === 'Tests' && ['Mock test', 'DPP', 'Subject test', 'Test series', 'Other'].includes(item.type)) || (kind === 'Planner' && ['DPP deadline', 'Topic deadline', 'Planner session'].includes(item.type))) && (!query.trim() || `${item.title} ${item.subtitle} ${item.text} ${item.type}`.toLowerCase().includes(query.trim().toLowerCase())) && (!from || (item.date && item.date >= from)) && (!to || (item.date && item.date <= to))).sort((a, b) => (b.date || '').localeCompare(a.date || '')).slice(0, 100);
  const filters = ['All items', 'Study log', 'Tests', 'Note', 'Planner'];
  return <><Intro title="Find the detail you need, right when you need it." text="Search across study logs, test results, notes, DPPs, and planned sessions in your SQLite workspace." icon={Search} count={filtered.length} suffix="results" /><div className="panel search-panel"><div className="global-search-input"><Search size={19} /><input aria-label="Search all records" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Try a subject, topic, test name, or keyword?" autoFocus /></div><div className="search-filters"><div className="filter-chips">{filters.map((item) => <button key={item} className={`filter-chip ${kind === item ? 'active' : ''}`} onClick={() => setKind(item)}>{item}</button>)}</div><Field label="From" type="date" name="from" value={from} onChange={(e) => setFrom(e.target.value)} /><Field label="To" type="date" name="to" value={to} onChange={(e) => setTo(e.target.value)} /></div></div>
    <div className="panel search-results"><SectionTitle eyebrow="MATCHING RECORDS" title={query || from || to ? `${filtered.length} matching results` : `${items.length} records ready to search`} action={<span className="count-badge">Showing {Math.min(filtered.length, 100)}</span>} />{filtered.length ? <div className="search-result-list">{filtered.map((item, index) => <article className="search-result" key={`${item.type}-${item.title}-${item.date}-${index}`}><div className={`result-type type-${item.type.toLowerCase().replace(/[^a-z]+/g, '-')}`}>{item.type}</div><div className="result-copy"><b>{item.title || item.type}</b><span>{item.subtitle}</span></div><time>{shortDate(item.date)}</time><button className="secondary-btn" onClick={() => navigate(item.page)}>Open <ChevronRight size={14} /></button></article>)}</div> : <Empty title="No matching records" detail="Try a different keyword or widen your date range." />}</div></>;
}
function Reports({ reports = {}, data }) {
  const { summary = {}, subjectSummary = [], weakAreas = [], mockTests = [], practiceTests = [] } = reports;
  return <><Intro title="Know what’s working. Focus where it matters." text="Use your real practice history to choose the next best topic to revisit." /><div className="page-intro report-export"><span>Progress report · {new Date().toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</span><div className="report-actions"><button className="secondary-btn" onClick={() => window.print()}><FileText size={16} />Export PDF</button><button className="secondary-btn" onClick={() => exportCsv(data)}><ArrowDownToLine size={16} />Export CSV</button></div></div>
    <section className="stats-grid report-stats"><StatCard icon={Clock3} label="Study log hours" value={`${fmt(summary.studyHours)}h`} note="Daily entries & planner" tone="violet" /><StatCard icon={Play} label="Focus timer hours" value={`${fmt(summary.focusHours, 2)}h`} note={`${summary.focusSessions || 0} saved sessions`} tone="cyan" /><StatCard icon={BookOpen} label="PYQs attempted" value={summary.questions || 0} note="Daily logs" tone="cyan" /><StatCard icon={Target} label="Question accuracy" value={`${fmt(summary.averageAccuracy)}%`} note="Weighted average" tone="green" /><StatCard icon={Trophy} label="Mock tests" value={summary.mockTests || 0} note={`${summary.practiceTests || 0} practice tests`} tone="amber" /></section>
    <section className="content-grid reports-grid"><div className="panel"><SectionTitle eyebrow="SUBJECT INSIGHTS" title="Accuracy by subject" />{subjectSummary.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><BarChart data={subjectSummary} layout="vertical" margin={{ top: 2, right: 18, bottom: 0, left: 10 }}><CartesianGrid horizontal={false} stroke="#edf0f6" strokeDasharray="4 5" /><XAxis type="number" domain={[0, 100]} axisLine={false} tickLine={false} tick={{ fill: '#8c93a5', fontSize: 11 }} /><YAxis dataKey="subject" type="category" width={108} axisLine={false} tickLine={false} tick={{ fill: '#5a6275', fontSize: 11 }} /><Tooltip formatter={(value) => [`${value}%`, 'Accuracy']} contentStyle={{ border: '1px solid #edf0f6', borderRadius: 12 }} /><Bar dataKey="accuracy" fill="#7668f5" radius={[0, 6, 6, 0]} maxBarSize={24} /></BarChart></ResponsiveContainer></div> : <Empty title="No subject breakdown yet" detail="Add daily study logs to build your report." />}</div>
    <div className="panel weak-panel"><SectionTitle eyebrow="FOCUS NEXT" title="Weak areas" action={<span className="weak-count">{weakAreas.length}</span>} /><p className="panel-description">Topics under 60% accuracy with at least 3 attempts.</p>{weakAreas.length ? <div className="weak-list">{weakAreas.map((item) => <div className="weak-item" key={`${item.subject}-${item.topic}`}><div className="weak-icon"><Target size={16} /></div><div className="weak-copy"><b>{item.topic}</b><span>{item.subject} · {item.attempted} questions</span></div><span className="accuracy-pill low">{fmt(item.accuracy)}%</span></div>)}</div> : <Empty title="No weak topics surfaced" detail="Log at least 3 PYQ attempts per topic to reveal focus areas." />}</div></section>
    <div className="panel"><SectionTitle eyebrow="SUBJECT BREAKDOWN" title="Practice overview" />{subjectSummary.length ? <div className="table-wrap"><table><thead><tr><th>Subject</th><th>Study log hours</th><th>Focus timer hours</th><th>Sessions</th><th>Questions</th><th>Accuracy</th><th>Progress</th></tr></thead><tbody>{subjectSummary.map((item) => <tr key={item.subject}><td><b>{item.subject}</b></td><td>{fmt(item.hours)}h</td><td>{fmt(item.focusHours, 2)}h</td><td>{item.sessions} / {item.focusSessions || 0} focus</td><td>{item.correct} / {item.attempted}</td><td><span className={`accuracy-pill ${item.accuracy >= 70 ? 'good' : item.accuracy < 50 ? 'low' : ''}`}>{fmt(item.accuracy)}%</span></td><td><div className="progress-track"><i className={item.accuracy < 60 ? 'progress-low' : ''} style={{ width: `${Math.min(100, item.accuracy)}%` }} /></div></td></tr>)}</tbody></table></div> : <Empty title="No subject breakdown yet" detail="Add daily study logs to build your report." />}</div>
    <section className="split-layout"><div className="panel"><SectionTitle eyebrow="SCORE HISTORY" title="Recent mocks" />{mockTests.length ? <MockTable tests={mockTests} /> : <Empty title="No mock scores yet" detail="Record your first mock test result." />}</div><div className="panel"><SectionTitle eyebrow="PRACTICE HISTORY" title="Recent DPPs & tests" />{practiceTests.length ? <div className="table-wrap"><table><thead><tr><th>Test</th><th>Date</th><th>Score</th></tr></thead><tbody>{practiceTests.slice(0, 6).map((item) => <tr key={item.id}><td><b>{item.test_name}</b><small className="cell-sub">{item.test_type} · {item.subject}</small></td><td>{shortDate(item.date)}</td><td>{fmt(item.score)} / {fmt(item.max_score)}</td></tr>)}</tbody></table></div> : <Empty title="No practice history yet" detail="Track DPPs and subject tests to see this report." />}</div></section>
  </>;
}
function exportCsv(data) {
  const rows = [['Type', 'Date', 'Subject / Name', 'Topic / Score', 'Hours / Accuracy']];
  data.logs.forEach((item) => rows.push(['Study log', item.date, item.subject, item.topic, item.hours]));
  data.focusSessions.forEach((item) => rows.push(['Focus timer', item.date, item.subject, item.topic, (Number(item.duration_minutes || 0) / 60).toFixed(2)]));
  data.tests.forEach((item) => rows.push(['Mock test', item.date, item.weak_subjects, item.score, item.accuracy]));
  data.practice.forEach((item) => rows.push([item.test_type, item.date, item.test_name, item.subject, item.accuracy]));
  const csv = rows.map((row) => row.map((cell) => `"${String(cell ?? '').replaceAll('"', '""')}"`).join(',')).join('\n');
  const link = document.createElement('a'); link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); link.download = 'gate-cse-progress.csv'; link.click(); URL.revokeObjectURL(link.href);
}
