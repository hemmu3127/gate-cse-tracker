import express from 'express';
import fs from 'fs';
import crypto from 'crypto';
import cors from 'cors';
import dotenv from 'dotenv';
import sqlite3 from 'sqlite3';
import path from 'path';
import { fileURLToPath } from 'url';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '../..');
const DB_PATH = process.env.SQLITE_DB_PATH || path.join(rootDir, 'gate_cse_tracker.db');
const app = express();
const PORT = Number(process.env.PORT) || 5001;
const JWT_SECRET = process.env.JWT_SECRET || 'gate-cse-tracker-local-secret';
const DEFAULT_USER_EMAIL = process.env.DEFAULT_USER_EMAIL || 'admin@gate.local';
const DEFAULT_USER_PASSWORD = process.env.DEFAULT_USER_PASSWORD || 'gate123';
const DEFAULT_USER_NAME = process.env.DEFAULT_USER_NAME || 'Legacy User';
const db = new sqlite3.Database(DB_PATH);

const hashPassword = (password, salt = crypto.randomBytes(16).toString('hex')) => {
  const hash = crypto.pbkdf2Sync(password, salt, 100000, 64, 'sha512').toString('hex');
  return { salt, hash };
};
const verifyPassword = (password, salt, hash) => crypto.pbkdf2Sync(password, salt, 100000, 64, 'sha512').toString('hex') === hash;
const createToken = (user) => {
  const payload = Buffer.from(JSON.stringify({ sub: user.id, email: user.email, name: user.name, iat: Date.now() })).toString('base64url');
  const sig = crypto.createHmac('sha256', JWT_SECRET).update(payload).digest('base64url');
  return `${payload}.${sig}`;
};
const parseToken = (token) => {
  if (!token || !token.startsWith('Bearer ')) return null;
  const raw = token.slice(7);
  const [payload, sig] = raw.split('.');
  if (!payload || !sig) return null;
  const expected = crypto.createHmac('sha256', JWT_SECRET).update(payload).digest('base64url');
  if (crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(sig))) {
    try { return JSON.parse(Buffer.from(payload, 'base64url').toString('utf8')); } catch { return null; }
  }
  return null;
};

function run(sql, params = []) {
  return new Promise((resolve, reject) => db.run(sql, params, function onRun(err) {
    if (err) reject(err);
    else resolve({ id: this.lastID, changes: this.changes });
  }));
}
function all(sql, params = []) {
  return new Promise((resolve, reject) => db.all(sql, params, (err, rows) => err ? reject(err) : resolve(rows)));
}
function one(sql, params = []) {
  return new Promise((resolve, reject) => db.get(sql, params, (err, row) => err ? reject(err) : resolve(row)));
}
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: process.env.APP_TIME_ZONE || 'Asia/Kolkata' }).format(new Date());
const number = (value, fallback = 0) => Number.isFinite(Number(value)) ? Number(value) : fallback;
const text = (value, fallback = '') => value == null ? fallback : String(value).trim();
const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
const fmtNumber = (value) => Number.isInteger(value) ? String(value) : value.toFixed(1);
function addDays(date, days) {
  const result = new Date(`${date}T00:00:00Z`);
  result.setUTCDate(result.getUTCDate() + days);
  return result.toISOString().slice(0, 10);
}
function currentWeekStart() {
  const date = new Date(`${today()}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() - ((date.getUTCDay() + 6) % 7));
  return date.toISOString().slice(0, 10);
}

async function ensureSchema() {
  const statements = [
    `CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password_hash TEXT, password_salt TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)`,
    `CREATE TABLE IF NOT EXISTS daily_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, subject TEXT, topic TEXT, hours REAL, pyqs_attempted INTEGER, pyqs_correct INTEGER, accuracy REAL, difficulty TEXT)`,
    `CREATE TABLE IF NOT EXISTS mock_tests (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, subject TEXT DEFAULT '', topic TEXT DEFAULT '', score REAL, accuracy REAL, time_taken REAL, weak_subjects TEXT, silly_mistakes INTEGER, correct_answers INTEGER DEFAULT 0, marks_obtained REAL DEFAULT 0, wrong_answers INTEGER DEFAULT 0, marks_lost REAL DEFAULT 0, questions_skipped INTEGER DEFAULT 0, time_of_completion TEXT DEFAULT '')`,
    `CREATE TABLE IF NOT EXISTS practice_tests (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, test_type TEXT, series_name TEXT, test_name TEXT, subject TEXT, topic TEXT DEFAULT '', score REAL, max_score REAL, accuracy REAL, time_taken REAL, notes TEXT)`,
    `CREATE TABLE IF NOT EXISTS pending_dpps (id INTEGER PRIMARY KEY AUTOINCREMENT, dpp_name TEXT NOT NULL, series_name TEXT DEFAULT '', subject TEXT DEFAULT 'Mixed / Full Syllabus', topic TEXT DEFAULT '', due_date TEXT, notes TEXT DEFAULT '', completed INTEGER DEFAULT 0, created_date TEXT)`,
    `CREATE TABLE IF NOT EXISTS topic_notes (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, topic TEXT, notes TEXT, youtube_link TEXT, resource_link TEXT, created_date TEXT, updated_date TEXT)`,
    `CREATE TABLE IF NOT EXISTS planner_events (id INTEGER PRIMARY KEY AUTOINCREMENT, event_date TEXT, subject TEXT, topic TEXT, hours REAL, priority INTEGER DEFAULT 2, note TEXT, completed INTEGER DEFAULT 0, link_url TEXT DEFAULT '')`,
    `CREATE TABLE IF NOT EXISTS topic_deadlines (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL, topic TEXT NOT NULL, deadline TEXT NOT NULL, start_date TEXT DEFAULT NULL, notes TEXT DEFAULT '', completed INTEGER DEFAULT 0, created_date TEXT, updated_date TEXT, UNIQUE(subject, topic))`,
    `CREATE TABLE IF NOT EXISTS pomodoro_sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, session_type TEXT, duration_minutes INTEGER, subject TEXT, completed INTEGER DEFAULT 1, topic TEXT DEFAULT '')`,
    `CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)`,
    `CREATE TABLE IF NOT EXISTS topic_reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL, topic TEXT NOT NULL, interval_days INTEGER NOT NULL, next_review_date TEXT NOT NULL, last_reviewed_date TEXT DEFAULT NULL, notes TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(subject, topic))`,
    `CREATE TABLE IF NOT EXISTS mock_test_mistakes (id INTEGER PRIMARY KEY AUTOINCREMENT, mock_test_id INTEGER NOT NULL, question_ref TEXT DEFAULT '', subject TEXT DEFAULT '', topic TEXT DEFAULT '', mistake_type TEXT DEFAULT '', reason TEXT DEFAULT '', correct_approach TEXT DEFAULT '', revision_task_id INTEGER DEFAULT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)`,
    `CREATE TABLE IF NOT EXISTS mock_test_schedules (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, event_date TEXT NOT NULL, start_time TEXT DEFAULT '', end_time TEXT DEFAULT '', duration_minutes INTEGER DEFAULT 180, subject TEXT DEFAULT 'Full syllabus', notes TEXT DEFAULT '', status TEXT DEFAULT 'Scheduled', result_mock_id INTEGER DEFAULT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)`,
    `CREATE TABLE IF NOT EXISTS weekly_goals (id INTEGER PRIMARY KEY AUTOINCREMENT, week_start TEXT NOT NULL UNIQUE, study_hours REAL NOT NULL DEFAULT 5, topics INTEGER NOT NULL DEFAULT 5, pyqs INTEGER NOT NULL DEFAULT 100, tests INTEGER NOT NULL DEFAULT 3, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)`,
  ];
  for (const sql of statements) await run(sql);

  const defaultUser = await one('SELECT id FROM users WHERE email = ?', [DEFAULT_USER_EMAIL]);
  if (!defaultUser) {
    const { salt, hash } = hashPassword(DEFAULT_USER_PASSWORD);
    await run('INSERT INTO users (name, email, password_hash, password_salt) VALUES (?, ?, ?, ?)', [DEFAULT_USER_NAME, DEFAULT_USER_EMAIL, hash, salt]);
  }

  const columns = await all('PRAGMA table_info(daily_logs)');
  if (!columns.some((column) => column.name === 'source_event_id')) {
    await run('ALTER TABLE daily_logs ADD COLUMN source_event_id INTEGER DEFAULT NULL');
  }
  if (!columns.some((column) => column.name === 'source_focus_session_id')) {
    await run('ALTER TABLE daily_logs ADD COLUMN source_focus_session_id INTEGER DEFAULT NULL');
  }
  if (!columns.some((column) => column.name === 'session_type')) {
    await run("ALTER TABLE daily_logs ADD COLUMN session_type TEXT DEFAULT 'Study'");
  }
  const testColumns = await all('PRAGMA table_info(mock_tests)');
  const migrations = {
    correct_answers: 'INTEGER DEFAULT 0', marks_obtained: 'REAL DEFAULT 0', wrong_answers: 'INTEGER DEFAULT 0',
    marks_lost: 'REAL DEFAULT 0', questions_skipped: 'INTEGER DEFAULT 0', time_of_completion: "TEXT DEFAULT ''",
    subject: "TEXT DEFAULT ''", topic: "TEXT DEFAULT ''",
  };
  for (const [name, definition] of Object.entries(migrations)) {
    if (!testColumns.some((column) => column.name === name)) await run(`ALTER TABLE mock_tests ADD COLUMN ${name} ${definition}`);
  }
  for (const [table, name, definition] of [
    ['practice_tests', 'topic', "TEXT DEFAULT ''"],
    ['pending_dpps', 'topic', "TEXT DEFAULT ''"],
    ['planner_events', 'link_url', "TEXT DEFAULT ''"],
    ['planner_events', 'start_time', "TEXT DEFAULT ''"],
    ['planner_events', 'end_time', "TEXT DEFAULT ''"],
    ['planner_events', 'source_review_id', 'INTEGER DEFAULT NULL'],
    ['planner_events', 'session_type', "TEXT DEFAULT 'Study'"],
  ]) {
    const tableColumns = await all(`PRAGMA table_info(${table})`);
    if (!tableColumns.some((column) => column.name === name)) await run(`ALTER TABLE ${table} ADD COLUMN ${name} ${definition}`);
  }
  await run("UPDATE planner_events SET session_type='Revision' WHERE source_review_id IS NOT NULL AND session_type='Study'");
}

app.use(cors());
app.use(express.json({ limit: '1mb' }));

async function authRequired(req, res, next) {
  if (req.path.startsWith('/auth')) return next();
  const authHeader = req.headers.authorization || '';
  const token = parseToken(authHeader);
  if (!token) return res.status(401).json({ message: 'Authentication required.' });
  const user = await one('SELECT id, name, email FROM users WHERE id = ?', [token.sub]);
  if (!user) return res.status(401).json({ message: 'User session invalid.' });
  req.user = user;
  next();
}

app.post('/api/auth/register', asyncRoute(async (req, res) => {
  const name = text(req.body.name || '').trim();
  const email = text(req.body.email || '').trim().toLowerCase();
  const password = text(req.body.password || '');
  if (!name || !email || password.length < 6) {
    return res.status(400).json({ message: 'Name, email, and a password of at least 6 characters are required.' });
  }
  const existing = await one('SELECT id FROM users WHERE email = ?', [email]);
  if (existing) return res.status(409).json({ message: 'An account with this email already exists.' });
  const { salt, hash } = hashPassword(password);
  await run('INSERT INTO users (name, email, password_hash, password_salt) VALUES (?, ?, ?, ?)', [name, email, hash, salt]);
  const record = await one('SELECT id, name, email FROM users WHERE email = ?', [email]);
  const token = createToken(record);
  res.status(201).json({ token, user: record });
}));

app.post('/api/auth/login', asyncRoute(async (req, res) => {
  const email = text(req.body.email || '').trim().toLowerCase();
  const password = text(req.body.password || '');
  const user = await one('SELECT id, name, email, password_hash, password_salt FROM users WHERE email = ?', [email]);
  if (!user || !verifyPassword(password, user.password_salt, user.password_hash)) {
    return res.status(401).json({ message: 'Invalid email or password.' });
  }
  const safeUser = { id: user.id, name: user.name, email: user.email };
  res.json({ token: createToken(safeUser), user: safeUser });
}));

app.get('/api/auth/me', asyncRoute(async (req, res) => {
  const authHeader = req.headers.authorization || '';
  const token = parseToken(authHeader);
  if (!token) return res.status(401).json({ message: 'Authentication required.' });
  const user = await one('SELECT id, name, email FROM users WHERE id = ?', [token.sub]);
  if (!user) return res.status(401).json({ message: 'User not found.' });
  res.json({ user });
}));

app.get('/api/health', (req, res) => res.json({ ok: true, database: path.basename(DB_PATH) }));

app.use('/api', authRequired);

function asyncRoute(handler) {
  return (req, res) => Promise.resolve(handler(req, res)).catch((error) => {
    console.error(error);
    res.status(500).json({ message: error.message || 'Unexpected server error' });
  });
}
function validateDate(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return false;
  const parsed = new Date(`${date}T00:00:00Z`);
  return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === date;
}
function validateTime(time) {
  if (!/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(time)) return false;
  return true;
}
function isWebUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'http:' || url.protocol === 'https:';
  } catch {
    return false;
  }
}
function notFound(res) { return res.status(404).json({ message: 'Record not found' }); }

function calculateStreak(studyDates) {
  const dates = new Set(studyDates.filter(Boolean).map((value) => String(value).slice(0, 10)));
  let cursor = new Date(`${today()}T12:00:00`);
  const currentDate = today();
  if (!dates.has(currentDate)) cursor.setDate(cursor.getDate() - 1);
  let streak = 0;
  while (dates.has(`${cursor.getFullYear()}-${String(cursor.getMonth() + 1).padStart(2, '0')}-${String(cursor.getDate()).padStart(2, '0')}`)) {
    streak += 1;
    cursor.setDate(cursor.getDate() - 1);
  }
  return streak;
}

async function savePlannerCompletion(eventId, completed) {
  const event = await one('SELECT * FROM planner_events WHERE id = ?', [eventId]);
  if (!event) return null;
  await run('UPDATE planner_events SET completed = ? WHERE id = ?', [completed ? 1 : 0, eventId]);
  if (completed) {
    const sessionType = event.session_type === 'Revision' || event.source_review_id ? 'Revision' : 'Study';
    await run(
      `INSERT INTO daily_logs (date,subject,topic,hours,pyqs_attempted,pyqs_correct,accuracy,difficulty,source_event_id,session_type)
       SELECT ?,?,?,?,?,?,?,?,?,?
       WHERE NOT EXISTS (SELECT 1 FROM daily_logs WHERE source_event_id = ?)`,
      [today(), event.subject, event.topic || '', number(event.hours), 0, 0, 0, 'Medium', eventId, sessionType, eventId],
    );
  } else {
    await run('DELETE FROM daily_logs WHERE source_event_id = ?', [eventId]);
  }
  return one('SELECT * FROM planner_events WHERE id = ?', [eventId]);
}

app.put('/api/settings/gate-date', asyncRoute(async (req, res) => {
  const gateDate = text(req.body.date);
  if (!validateDate(gateDate)) return res.status(400).json({ message: 'Enter a valid GATE exam date.' });
  await run('INSERT INTO app_settings (key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', ['gate_exam_date', gateDate]);
  res.json({ date: gateDate });
}));

app.get('/api/focus-sessions', asyncRoute(async (req, res) => {
  res.json(await all('SELECT * FROM pomodoro_sessions WHERE session_type = ? AND completed = 1 ORDER BY date DESC, id DESC', ['focus']));
}));

app.post('/api/focus-sessions', asyncRoute(async (req, res) => {
  const date = text(req.body.date, today());
  const subject = text(req.body.subject);
  const topic = text(req.body.topic);
  const durationMinutes = Math.floor(number(req.body.durationMinutes));
  if (!validateDate(date) || !subject || durationMinutes < 1 || durationMinutes > 1440) {
    return res.status(400).json({ message: 'Provide a valid date, subject, and focus duration between 1 and 1440 minutes.' });
  }
  const session = await run(
    'INSERT INTO pomodoro_sessions (date,session_type,duration_minutes,subject,topic,completed) VALUES (?,?,?,?,?,1)',
    [date, 'focus', durationMinutes, subject, topic],
  );
  res.status(201).json(await one('SELECT * FROM pomodoro_sessions WHERE id = ?', [session.id]));
}));

app.get('/api/topics', asyncRoute(async (req, res) => {
  res.json(await all(`SELECT subject, topic FROM daily_logs WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM topic_notes WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM planner_events WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM topic_deadlines WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM topic_reviews WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM mock_tests WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM practice_tests WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM pending_dpps WHERE TRIM(COALESCE(topic, '')) <> ''
    UNION SELECT subject, topic FROM pomodoro_sessions WHERE session_type = 'focus' AND TRIM(COALESCE(topic, '')) <> ''
    ORDER BY subject, topic`));
}));

app.get('/api/topic-analysis', asyncRoute(async (req, res) => {
  const [logs, focusSessions, mocks, practice] = await Promise.all([
    all(`SELECT subject,topic,hours,pyqs_attempted,pyqs_correct FROM daily_logs
      WHERE source_focus_session_id IS NULL AND TRIM(COALESCE(topic, '')) <> ''`),
    all(`SELECT subject,topic,duration_minutes FROM pomodoro_sessions
      WHERE session_type = 'focus' AND completed = 1 AND TRIM(COALESCE(topic, '')) <> ''`),
    all(`SELECT subject,topic,accuracy,score FROM mock_tests WHERE TRIM(COALESCE(topic, '')) <> ''`),
    all(`SELECT subject,topic,accuracy,score FROM practice_tests WHERE TRIM(COALESCE(topic, '')) <> ''`),
  ]);
  const items = new Map();
  const getItem = (subject, topic) => {
    const key = `${subject || 'General'}\u0000${topic}`;
    if (!items.has(key)) items.set(key, { subject: subject || 'General', topic, sessions: 0, logHours: 0, focusHours: 0, focusSessions: 0, attempted: 0, correct: 0, tests: 0, testAccuracyTotal: 0, testScoreTotal: 0 });
    return items.get(key);
  };
  for (const row of logs) {
    const item = getItem(row.subject, row.topic);
    item.sessions += 1;
    item.logHours += number(row.hours);
    item.attempted += number(row.pyqs_attempted);
    item.correct += number(row.pyqs_correct);
  }
  for (const row of focusSessions) {
    const item = getItem(row.subject, row.topic);
    item.focusSessions += 1;
    item.focusHours += number(row.duration_minutes) / 60;
  }
  for (const row of [...mocks, ...practice]) {
    const item = getItem(row.subject, row.topic);
    item.tests += 1;
    item.testAccuracyTotal += number(row.accuracy);
    item.testScoreTotal += number(row.score);
  }
  res.json([...items.values()].map((row) => ({
    ...row,
    logHours: Number(number(row.logHours).toFixed(2)),
    focusHours: Number(number(row.focusHours).toFixed(2)),
    attempted: number(row.attempted),
    correct: number(row.correct),
    accuracy: row.attempted ? Number((number(row.correct) / number(row.attempted) * 100).toFixed(1)) : 0,
    averageTestAccuracy: row.tests ? Number((row.testAccuracyTotal / row.tests).toFixed(1)) : 0,
    averageTestScore: row.tests ? Number((row.testScoreTotal / row.tests).toFixed(1)) : 0,
  })));
}));

app.get('/api/dashboard', asyncRoute(async (req, res) => {
  const [logs, tests, practice, events, notes, dpps, focusSessions, gateDateRow, completedEventDates] = await Promise.all([
    all('SELECT * FROM daily_logs WHERE source_focus_session_id IS NULL ORDER BY date DESC, id DESC'),
    all('SELECT * FROM mock_tests ORDER BY date DESC, id DESC'),
    all('SELECT * FROM practice_tests ORDER BY date DESC, id DESC'),
    all('SELECT * FROM planner_events ORDER BY event_date, priority, id'),
    one('SELECT COUNT(*) AS count FROM topic_notes'),
    one('SELECT COUNT(*) AS count FROM pending_dpps WHERE completed = 0'),
    all('SELECT * FROM pomodoro_sessions WHERE session_type = ? AND completed = 1 ORDER BY date DESC, id DESC', ['focus']),
    one('SELECT value FROM app_settings WHERE key = ?', ['gate_exam_date']),
    all('SELECT DISTINCT event_date AS date FROM planner_events WHERE completed = 1'),
  ]);
  const totalHours = logs.reduce((sum, row) => sum + number(row.hours), 0);
  const focusHours = focusSessions.reduce((sum, row) => sum + number(row.duration_minutes) / 60, 0);
  const attempted = logs.reduce((sum, row) => sum + number(row.pyqs_attempted), 0);
  const correct = logs.reduce((sum, row) => sum + number(row.pyqs_correct), 0);
  const subjects = {};
  for (const row of logs) {
    const name = row.subject || 'General';
    const item = subjects[name] || (subjects[name] = { name, hours: 0, attempted: 0, correct: 0 });
    item.hours += number(row.hours); item.attempted += number(row.pyqs_attempted); item.correct += number(row.pyqs_correct);
  }
  const days = Array.from({ length: 7 }, (_, index) => {
    const iso = new Date(Date.parse(`${today()}T12:00:00Z`) - (6 - index) * 86400000).toISOString().slice(0, 10);
    const dayLogs = logs.filter((row) => row.date === iso);
    const dayFocus = focusSessions.filter((row) => row.date === iso);
    const day = new Date(`${iso}T12:00:00Z`);
    const hours = dayLogs.reduce((sum, row) => sum + number(row.hours), 0);
    const timerHours = dayFocus.reduce((sum, row) => sum + number(row.duration_minutes) / 60, 0);
    return { date: iso, label: day.toLocaleDateString('en-US', { weekday: 'short', timeZone: 'UTC' }), hours: Number(hours.toFixed(2)), focusHours: Number(timerHours.toFixed(2)) };
  });
  const gateExamDate = gateDateRow?.value || '2027-02-01';
  const daysToGate = Math.ceil((Date.parse(`${gateExamDate}T00:00:00Z`) - Date.parse(`${today()}T00:00:00Z`)) / 86400000);
  const focusMinutesToday = focusSessions.filter((row) => row.date === today()).reduce((sum, row) => sum + number(row.duration_minutes), 0);
  const studyDates = logs.map((row) => row.date)
    .concat(focusSessions.map((row) => row.date), completedEventDates.map((row) => row.date));
  res.json({
    stats: { totalHours: Number(totalHours.toFixed(2)), focusHours: Number(focusHours.toFixed(2)), totalPyqs: attempted, averageAccuracy: attempted ? Number((correct / attempted * 100).toFixed(1)) : 0, mockTestsCount: tests.length, averageScore: tests.length ? Number((tests.reduce((sum, row) => sum + number(row.score), 0) / tests.length).toFixed(1)) : 0, practiceTestsCount: practice.length, upcomingDpps: dpps.count, notesCount: notes.count, streak: calculateStreak(studyDates), focusSessionsToday: focusSessions.filter((row) => row.date === today()).length, focusMinutesToday },
    subjectChart: Object.values(subjects).map((item) => ({ ...item, hours: Number(item.hours.toFixed(1)), accuracy: item.attempted ? Number((item.correct / item.attempted * 100).toFixed(1)) : 0 })).sort((a, b) => b.hours - a.hours).slice(0, 8),
    weeklyTrend: days,
    latestMockTests: tests.slice(0, 5).map(mockTestResponse),
    recentLogs: logs.slice(0, 5),
    upcomingEvents: events.filter((event) => !event.completed && event.event_date >= today()).slice(0, 5),
    recentFocusSessions: focusSessions.slice(0, 5),
    gateExamDate,
    daysToGate,
  });
}));

function mockTestResponse(row) {
  return { ...row, timeTaken: row.time_taken, weakSubjects: row.weak_subjects, sillyMistakes: row.silly_mistakes, correctAnswers: row.correct_answers, marksObtained: row.marks_obtained, wrongAnswers: row.wrong_answers, marksLost: row.marks_lost, questionsSkipped: row.questions_skipped, timeOfCompletion: row.time_of_completion };
}
app.get('/api/mock-tests', asyncRoute(async (req, res) => res.json((await all('SELECT * FROM mock_tests ORDER BY date DESC, id DESC')).map(mockTestResponse))));
app.post('/api/mock-tests', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.date, today());
  if (!validateDate(date)) return res.status(400).json({ message: 'Enter a valid test date.' });
  const result = await run(`INSERT INTO mock_tests (date,subject,topic,score,accuracy,time_taken,weak_subjects,silly_mistakes,correct_answers,marks_obtained,wrong_answers,marks_lost,questions_skipped,time_of_completion) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)`, [date, text(p.subject), text(p.topic), number(p.score), clamp(number(p.accuracy), 0, 100), number(p.timeTaken), text(p.weakSubjects), number(p.sillyMistakes), number(p.correctAnswers), number(p.marksObtained), number(p.wrongAnswers), number(p.marksLost), number(p.questionsSkipped), text(p.timeOfCompletion)]);
  res.status(201).json(mockTestResponse(await one('SELECT * FROM mock_tests WHERE id = ?', [result.id])));
}));
app.put('/api/mock-tests/:id', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.date);
  if (!validateDate(date)) return res.status(400).json({ message: 'Enter a valid test date.' });
  const result = await run(`UPDATE mock_tests SET date=?,subject=?,topic=?,score=?,accuracy=?,time_taken=?,weak_subjects=?,silly_mistakes=?,correct_answers=?,marks_obtained=?,wrong_answers=?,marks_lost=?,questions_skipped=?,time_of_completion=? WHERE id=?`, [date, text(p.subject), text(p.topic), number(p.score), clamp(number(p.accuracy), 0, 100), number(p.timeTaken), text(p.weakSubjects), number(p.sillyMistakes), number(p.correctAnswers), number(p.marksObtained), number(p.wrongAnswers), number(p.marksLost), number(p.questionsSkipped), text(p.timeOfCompletion), number(req.params.id)]);
  if (!result.changes) return notFound(res);
  res.json(mockTestResponse(await one('SELECT * FROM mock_tests WHERE id = ?', [number(req.params.id)])));
}));
app.delete('/api/mock-tests/:id', asyncRoute(async (req, res) => {
  const result = await run('DELETE FROM mock_tests WHERE id = ?', [number(req.params.id)]);
  if (!result.changes) return notFound(res); res.status(204).end();
}));

app.get('/api/mock-schedules', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM mock_test_schedules ORDER BY event_date,start_time,id'))));
app.post('/api/mock-schedules', asyncRoute(async (req, res) => {
  const p = req.body;
  const date = text(p.eventDate);
  const name = text(p.name);
  const startTime = text(p.startTime);
  const endTime = text(p.endTime);
  const durationMinutes = Math.max(1, Math.floor(number(p.durationMinutes, 180)));
  if (!validateDate(date) || !name) return res.status(400).json({ message: 'Enter a mock name and valid calendar date.' });
  if (Boolean(startTime) !== Boolean(endTime) || (startTime && (!validateTime(startTime) || !validateTime(endTime) || endTime <= startTime))) {
    return res.status(400).json({ message: 'Enter both start and end time, and make sure the end time is after the start time.' });
  }
  const result = await run(
    'INSERT INTO mock_test_schedules (name,event_date,start_time,end_time,duration_minutes,subject,notes,status,updated_at) VALUES (?,?,?,?,?,?,?,?,?)',
    [name, date, startTime, endTime, durationMinutes, text(p.subject, 'Full syllabus'), text(p.notes), 'Scheduled', new Date().toISOString()],
  );
  res.status(201).json(await one('SELECT * FROM mock_test_schedules WHERE id=?', [result.id]));
}));
app.put('/api/mock-schedules/:id', asyncRoute(async (req, res) => {
  const p = req.body;
  const id = number(req.params.id);
  const date = text(p.eventDate);
  const name = text(p.name);
  const startTime = text(p.startTime);
  const endTime = text(p.endTime);
  const durationMinutes = Math.max(1, Math.floor(number(p.durationMinutes, 180)));
  if (!validateDate(date) || !name) return res.status(400).json({ message: 'Enter a mock name and valid calendar date.' });
  if (Boolean(startTime) !== Boolean(endTime) || (startTime && (!validateTime(startTime) || !validateTime(endTime) || endTime <= startTime))) {
    return res.status(400).json({ message: 'Enter both start and end time, and make sure the end time is after the start time.' });
  }
  const existing = await one('SELECT id FROM mock_test_schedules WHERE id=?', [id]);
  if (!existing) return notFound(res);
  await run(
    'UPDATE mock_test_schedules SET name=?,event_date=?,start_time=?,end_time=?,duration_minutes=?,subject=?,notes=?,updated_at=? WHERE id=?',
    [name, date, startTime, endTime, durationMinutes, text(p.subject, 'Full syllabus'), text(p.notes), new Date().toISOString(), id],
  );
  res.json(await one('SELECT * FROM mock_test_schedules WHERE id=?', [id]));
}));
app.patch('/api/mock-schedules/:id', asyncRoute(async (req, res) => {
  const id = number(req.params.id);
  const existing = await one('SELECT * FROM mock_test_schedules WHERE id=?', [id]);
  if (!existing) return notFound(res);
  const status = ['Scheduled', 'Completed', 'Missed', 'Postponed'].includes(text(req.body.status)) ? text(req.body.status) : existing.status;
  await run('UPDATE mock_test_schedules SET status=?,updated_at=? WHERE id=?', [status, new Date().toISOString(), id]);
  res.json(await one('SELECT * FROM mock_test_schedules WHERE id=?', [id]));
}));
app.delete('/api/mock-schedules/:id', asyncRoute(async (req, res) => {
  const result = await run('DELETE FROM mock_test_schedules WHERE id=?', [number(req.params.id)]);
  if (!result.changes) return notFound(res); res.status(204).end();
}));

app.get('/api/topic-reviews', asyncRoute(async (req, res) => {
  res.json(await all('SELECT * FROM topic_reviews ORDER BY next_review_date, subject, topic'));
}));
app.post('/api/topic-reviews', asyncRoute(async (req, res) => {
  const subject = text(req.body.subject);
  const topic = text(req.body.topic);
  const intervalDays = Math.floor(number(req.body.intervalDays));
  const nextReviewDate = text(req.body.nextReviewDate) || addDays(today(), intervalDays);
  if (!subject || !topic || intervalDays < 1 || intervalDays > 365 || !validateDate(nextReviewDate)) {
    return res.status(400).json({ message: 'Enter a subject, topic, valid due date, and review interval from 1 to 365 days.' });
  }
  const now = new Date().toISOString();
  await run(`INSERT INTO topic_reviews (subject,topic,interval_days,next_review_date,notes,created_at,updated_at)
    VALUES (?,?,?,?,?,?,?) ON CONFLICT(subject,topic) DO UPDATE SET interval_days=excluded.interval_days,
    next_review_date=excluded.next_review_date,notes=excluded.notes,updated_at=excluded.updated_at`,
  [subject, topic, intervalDays, nextReviewDate, text(req.body.notes), now, now]);
  const review = await one('SELECT * FROM topic_reviews WHERE subject=? AND topic=?', [subject, topic]);
  await run('DELETE FROM planner_events WHERE source_review_id=? AND completed=0', [review.id]);
  await run(
    'INSERT INTO planner_events (event_date,subject,topic,hours,priority,note,completed,source_review_id,session_type) VALUES (?,?,?,?,?,?,0,?,?)',
    [nextReviewDate, subject, topic, 1, 2, text(req.body.notes) || 'Spaced revision session', review.id, 'Revision'],
  );
  res.status(201).json(review);
}));
app.patch('/api/topic-reviews/:id', asyncRoute(async (req, res) => {
  const id = number(req.params.id);
  const review = await one('SELECT * FROM topic_reviews WHERE id=?', [id]);
  if (!review) return notFound(res);
  const reviewedDate = today();
  const dueEvent = await one('SELECT id FROM planner_events WHERE source_review_id=? AND completed=0 ORDER BY event_date DESC,id DESC LIMIT 1', [id]);
  if (dueEvent) await savePlannerCompletion(dueEvent.id, true);
  const nextReviewDate = addDays(reviewedDate, review.interval_days);
  await run('UPDATE topic_reviews SET last_reviewed_date=?,next_review_date=?,updated_at=? WHERE id=?',
    [reviewedDate, nextReviewDate, new Date().toISOString(), id]);
  await run('DELETE FROM planner_events WHERE source_review_id=? AND completed=0', [id]);
  await run(
    'INSERT INTO planner_events (event_date,subject,topic,hours,priority,note,completed,source_review_id,session_type) VALUES (?,?,?,?,?,?,0,?,?)',
    [nextReviewDate, review.subject, review.topic, 1, 2, review.notes || 'Spaced revision session', id, 'Revision'],
  );
  res.json(await one('SELECT * FROM topic_reviews WHERE id=?', [id]));
}));
app.delete('/api/topic-reviews/:id', asyncRoute(async (req, res) => {
  await run('DELETE FROM planner_events WHERE source_review_id=?', [number(req.params.id)]);
  const result = await run('DELETE FROM topic_reviews WHERE id=?', [number(req.params.id)]);
  if (!result.changes) return notFound(res);
  res.status(204).end();
}));

app.get('/api/mock-mistakes', asyncRoute(async (req, res) => {
  res.json(await all(`SELECT m.*, t.date AS test_date, t.subject AS test_subject, t.topic AS test_topic,
    t.score AS test_score FROM mock_test_mistakes m LEFT JOIN mock_tests t ON t.id=m.mock_test_id
    ORDER BY m.created_at DESC, m.id DESC`));
}));
app.post('/api/mock-mistakes', asyncRoute(async (req, res) => {
  const mockTestId = Math.floor(number(req.body.mockTestId));
  const questionRef = text(req.body.questionRef);
  const subject = text(req.body.subject);
  const topic = text(req.body.topic);
  const mistakeType = text(req.body.mistakeType);
  if (!mockTestId || !await one('SELECT id FROM mock_tests WHERE id=?', [mockTestId])) {
    return res.status(400).json({ message: 'Select a saved mock test for this mistake.' });
  }
  if (!subject || !topic || !mistakeType) {
    return res.status(400).json({ message: 'Subject, topic, and mistake type are required.' });
  }
  const result = await run(`INSERT INTO mock_test_mistakes
    (mock_test_id,question_ref,subject,topic,mistake_type,reason,correct_approach)
    VALUES (?,?,?,?,?,?,?)`, [mockTestId, questionRef, subject, topic, mistakeType, text(req.body.reason), text(req.body.correctApproach)]);
  res.status(201).json(await one(`SELECT m.*, t.date AS test_date, t.subject AS test_subject, t.topic AS test_topic,
    t.score AS test_score FROM mock_test_mistakes m LEFT JOIN mock_tests t ON t.id=m.mock_test_id WHERE m.id=?`, [result.id]));
}));
app.post('/api/mock-mistakes/:id/create-task', asyncRoute(async (req, res) => {
  const mistake = await one('SELECT * FROM mock_test_mistakes WHERE id=?', [number(req.params.id)]);
  if (!mistake) return notFound(res);
  if (mistake.revision_task_id) {
    const existingTask = await one('SELECT * FROM pending_dpps WHERE id=?', [mistake.revision_task_id]);
    if (existingTask) return res.json(existingTask);
  }
  const taskName = `Review mock mistake${mistake.question_ref ? ` · ${mistake.question_ref}` : ''}`;
  const taskNotes = [mistake.mistake_type, mistake.reason, mistake.correct_approach && `Correct approach: ${mistake.correct_approach}`]
    .filter(Boolean).join(' — ');
  const result = await run(`INSERT INTO pending_dpps (dpp_name,series_name,subject,topic,due_date,notes,created_date)
    VALUES (?,?,?,?,?,?,?)`, [taskName, 'Mock test review', mistake.subject, mistake.topic, today(), taskNotes, today()]);
  await run('UPDATE mock_test_mistakes SET revision_task_id=? WHERE id=?', [result.id, mistake.id]);
  res.status(201).json(await one('SELECT * FROM pending_dpps WHERE id=?', [result.id]));
}));
app.delete('/api/mock-mistakes/:id', asyncRoute(async (req, res) => {
  const result = await run('DELETE FROM mock_test_mistakes WHERE id=?', [number(req.params.id)]);
  if (!result.changes) return notFound(res);
  res.status(204).end();
}));

app.get('/api/weekly-goals', asyncRoute(async (req, res) => {
  const weekStart = currentWeekStart();
  const weekEnd = addDays(weekStart, 6);
  const stored = await one('SELECT * FROM weekly_goals WHERE week_start=?', [weekStart]);
  const [logs, focus, mocks, practice] = await Promise.all([
    all(`SELECT date,subject,topic,hours,pyqs_attempted FROM daily_logs
      WHERE source_focus_session_id IS NULL AND date BETWEEN ? AND ?`, [weekStart, weekEnd]),
    all(`SELECT date,subject,topic,duration_minutes FROM pomodoro_sessions
      WHERE session_type='focus' AND completed=1 AND date BETWEEN ? AND ?`, [weekStart, weekEnd]),
    one('SELECT COUNT(*) AS count FROM mock_tests WHERE date BETWEEN ? AND ?', [weekStart, weekEnd]),
    one('SELECT COUNT(*) AS count FROM practice_tests WHERE date BETWEEN ? AND ?', [weekStart, weekEnd]),
  ]);
  const studiedTopics = new Set([...logs, ...focus]
    .filter((row) => text(row.topic))
    .map((row) => `${text(row.subject, 'General').toLowerCase()}\\u0000${text(row.topic).toLowerCase()}`));
  const actuals = {
    studyHours: Number((logs.reduce((sum, row) => sum + number(row.hours), 0)
      + focus.reduce((sum, row) => sum + number(row.duration_minutes) / 60, 0)).toFixed(2)),
    topics: studiedTopics.size,
    pyqs: logs.reduce((sum, row) => sum + number(row.pyqs_attempted), 0),
    tests: number(mocks.count) + number(practice.count),
  };
  const targets = {
    studyHours: number(stored?.study_hours, 5),
    topics: number(stored?.topics, 5),
    pyqs: number(stored?.pyqs, 100),
    tests: number(stored?.tests, 3),
  };
  const progress = Object.fromEntries(Object.entries(actuals).map(([key, value]) => [
    key, targets[key] ? Math.min(100, Math.round(value / targets[key] * 100)) : 100,
  ]));
  const suggestions = Object.entries({ studyHours: 'study hours', topics: 'topics', pyqs: 'PYQs', tests: 'tests' })
    .filter(([key]) => actuals[key] < targets[key])
    .map(([key, label]) => `${fmtNumber(targets[key] - actuals[key])} more ${label} to reach your weekly goal`);
  res.json({
    weekStart, weekEnd, targets, actuals, progress,
    review: suggestions.length ? suggestions : ['All weekly targets reached. Great work—set a stretch goal next week.'],
  });
}));
app.put('/api/weekly-goals', asyncRoute(async (req, res) => {
  const weekStart = currentWeekStart();
  const targets = {
    studyHours: number(req.body.studyHours, -1),
    topics: Math.floor(number(req.body.topics, -1)),
    pyqs: Math.floor(number(req.body.pyqs, -1)),
    tests: Math.floor(number(req.body.tests, -1)),
  };
  if (targets.studyHours < 0 || targets.studyHours > 168 || targets.topics < 0 || targets.topics > 500
    || targets.pyqs < 0 || targets.pyqs > 10000 || targets.tests < 0 || targets.tests > 100) {
    return res.status(400).json({ message: 'Use non-negative weekly targets within the allowed limits.' });
  }
  await run(`INSERT INTO weekly_goals (week_start,study_hours,topics,pyqs,tests,updated_at)
    VALUES (?,?,?,?,?,?) ON CONFLICT(week_start) DO UPDATE SET study_hours=excluded.study_hours,
    topics=excluded.topics,pyqs=excluded.pyqs,tests=excluded.tests,updated_at=excluded.updated_at`,
  [weekStart, targets.studyHours, targets.topics, targets.pyqs, targets.tests, new Date().toISOString()]);
  res.json({ saved: true, weekStart });
}));

app.get('/api/daily-logs', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM daily_logs WHERE source_focus_session_id IS NULL ORDER BY date DESC, id DESC'))));
app.post('/api/daily-logs', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.date, today()); const attempted = Math.max(0, Math.floor(number(p.pyqsAttempted)));
  const correct = clamp(Math.floor(number(p.pyqsCorrect)), 0, attempted);
  if (!validateDate(date) || !text(p.subject)) return res.status(400).json({ message: 'Choose a valid date and subject.' });
  const sessionType = text(p.sessionType, 'Study') === 'Revision' ? 'Revision' : 'Study';
  const result = await run('INSERT INTO daily_logs (date,subject,topic,hours,pyqs_attempted,pyqs_correct,accuracy,difficulty,session_type) VALUES (?,?,?,?,?,?,?,?,?)', [date, text(p.subject), text(p.topic), Math.max(0, number(p.hours)), attempted, correct, attempted ? correct / attempted * 100 : 0, text(p.difficulty, 'Medium'), sessionType]);
  res.status(201).json(await one('SELECT * FROM daily_logs WHERE id = ?', [result.id]));
}));
app.put('/api/daily-logs/:id', asyncRoute(async (req, res) => {
  const p = req.body; const attempted = Math.max(0, Math.floor(number(p.pyqsAttempted))); const correct = clamp(Math.floor(number(p.pyqsCorrect)), 0, attempted); const date = text(p.date);
  if (!validateDate(date) || !text(p.subject)) return res.status(400).json({ message: 'Choose a valid date and subject.' });
  const sessionType = text(p.sessionType, 'Study') === 'Revision' ? 'Revision' : 'Study';
  const result = await run('UPDATE daily_logs SET date=?,subject=?,topic=?,hours=?,pyqs_attempted=?,pyqs_correct=?,accuracy=?,difficulty=?,session_type=? WHERE id=?', [date, text(p.subject), text(p.topic), Math.max(0, number(p.hours)), attempted, correct, attempted ? correct / attempted * 100 : 0, text(p.difficulty, 'Medium'), sessionType, number(req.params.id)]);
  if (!result.changes) return notFound(res); res.json(await one('SELECT * FROM daily_logs WHERE id=?', [number(req.params.id)]));
}));
app.delete('/api/daily-logs/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM daily_logs WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

app.get('/api/practice-tests', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM practice_tests ORDER BY date DESC,id DESC'))));
app.post('/api/practice-tests', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.date, today()); const maxScore = Math.max(0, number(p.maxScore)); const score = Math.max(0, number(p.score));
  if (!validateDate(date) || !text(p.testName)) return res.status(400).json({ message: 'Enter a valid date and test name.' });
  const result = await run('INSERT INTO practice_tests (date,test_type,series_name,test_name,subject,topic,score,max_score,accuracy,time_taken,notes) VALUES (?,?,?,?,?,?,?,?,?,?,?)', [date, text(p.testType, 'DPP'), text(p.seriesName), text(p.testName), text(p.subject), text(p.topic), score, maxScore, maxScore ? Math.min(score / maxScore * 100, 100) : 0, Math.max(0, number(p.timeTaken)), text(p.notes)]);
  res.status(201).json(await one('SELECT * FROM practice_tests WHERE id=?', [result.id]));
}));
app.put('/api/practice-tests/:id', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.date); const maxScore = Math.max(0, number(p.maxScore)); const score = Math.max(0, number(p.score));
  if (!validateDate(date) || !text(p.testName)) return res.status(400).json({ message: 'Enter a valid date and test name.' });
  const result = await run('UPDATE practice_tests SET date=?,test_type=?,series_name=?,test_name=?,subject=?,topic=?,score=?,max_score=?,accuracy=?,time_taken=?,notes=? WHERE id=?', [date, text(p.testType, 'DPP'), text(p.seriesName), text(p.testName), text(p.subject), text(p.topic), score, maxScore, maxScore ? Math.min(score / maxScore * 100, 100) : 0, Math.max(0, number(p.timeTaken)), text(p.notes), number(req.params.id)]);
  if (!result.changes) return notFound(res);
  res.json(await one('SELECT * FROM practice_tests WHERE id=?', [number(req.params.id)]));
}));
app.delete('/api/practice-tests/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM practice_tests WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

app.get('/api/pending-dpps', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM pending_dpps ORDER BY completed ASC,due_date ASC,id DESC'))));
app.post('/api/pending-dpps', asyncRoute(async (req, res) => {
  const p = req.body; const dueDate = text(p.dueDate);
  if (!text(p.dppName)) return res.status(400).json({ message: 'Give this DPP a name.' });
  if (dueDate && !validateDate(dueDate)) return res.status(400).json({ message: 'Enter a valid DPP due date.' });
  const result = await run('INSERT INTO pending_dpps (dpp_name,series_name,subject,topic,due_date,notes,created_date) VALUES (?,?,?,?,?,?,?)', [text(p.dppName), text(p.seriesName), text(p.subject, 'Mixed / Full Syllabus'), text(p.topic), dueDate, text(p.notes), today()]);
  res.status(201).json(await one('SELECT * FROM pending_dpps WHERE id=?', [result.id]));
}));
app.put('/api/pending-dpps/:id', asyncRoute(async (req, res) => {
  const p = req.body; const dueDate = text(p.dueDate);
  if (!text(p.dppName)) return res.status(400).json({ message: 'Give this DPP a name.' });
  if (dueDate && !validateDate(dueDate)) return res.status(400).json({ message: 'Enter a valid DPP due date.' });
  const result = await run('UPDATE pending_dpps SET dpp_name=?,series_name=?,subject=?,topic=?,due_date=?,notes=? WHERE id=?', [text(p.dppName), text(p.seriesName), text(p.subject, 'Mixed / Full Syllabus'), text(p.topic), dueDate, text(p.notes), number(req.params.id)]);
  if (!result.changes) return notFound(res);
  res.json(await one('SELECT * FROM pending_dpps WHERE id=?', [number(req.params.id)]));
}));
app.patch('/api/pending-dpps/:id', asyncRoute(async (req, res) => { const result = await run('UPDATE pending_dpps SET completed=? WHERE id=?', [req.body.completed ? 1 : 0, number(req.params.id)]); if (!result.changes) return notFound(res); res.json(await one('SELECT * FROM pending_dpps WHERE id=?', [number(req.params.id)])); }));
app.delete('/api/pending-dpps/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM pending_dpps WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

app.get('/api/planner-events', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM planner_events ORDER BY event_date,priority,id'))));
app.post('/api/planner-events', asyncRoute(async (req, res) => {
  const p = req.body; const date = text(p.eventDate, today());
  const hours = number(p.hours);
  const linkUrl = text(p.linkUrl);
  const startTime = text(p.startTime);
  const endTime = text(p.endTime);
  const sessionType = text(p.sessionType, 'Study') === 'Revision' ? 'Revision' : 'Study';
  if (!validateDate(date) || !text(p.subject) || hours <= 0) return res.status(400).json({ message: 'Choose a valid date and subject, and enter estimated study time greater than zero.' });
  if (Boolean(startTime) !== Boolean(endTime) || (startTime && (!validateTime(startTime) || !validateTime(endTime) || endTime <= startTime))) {
    return res.status(400).json({ message: 'Enter both slot times and make sure the end time is after the start time.' });
  }
  if (linkUrl && !isWebUrl(linkUrl)) return res.status(400).json({ message: 'Enter a valid http or https link.' });
  const result = await run('INSERT INTO planner_events (event_date,subject,topic,hours,priority,note,link_url,start_time,end_time,session_type) VALUES (?,?,?,?,?,?,?,?,?,?)', [date, text(p.subject), text(p.topic), hours, clamp(Math.floor(number(p.priority, 2)), 1, 3), text(p.note), linkUrl, startTime, endTime, sessionType]);
  res.status(201).json(await one('SELECT * FROM planner_events WHERE id=?', [result.id]));
}));
app.put('/api/planner-events/:id', asyncRoute(async (req, res) => {
  const p = req.body;
  const id = number(req.params.id);
  const date = text(p.eventDate);
  const hours = number(p.hours);
  const linkUrl = text(p.linkUrl);
  const startTime = text(p.startTime);
  const endTime = text(p.endTime);
  const sessionType = text(p.sessionType, 'Study') === 'Revision' ? 'Revision' : 'Study';
  if (!validateDate(date) || !text(p.subject) || hours <= 0) return res.status(400).json({ message: 'Choose a valid date and subject, and enter estimated study time greater than zero.' });
  if (Boolean(startTime) !== Boolean(endTime) || (startTime && (!validateTime(startTime) || !validateTime(endTime) || endTime <= startTime))) {
    return res.status(400).json({ message: 'Enter both slot times and make sure the end time is after the start time.' });
  }
  if (linkUrl && !isWebUrl(linkUrl)) return res.status(400).json({ message: 'Enter a valid http or https link.' });
  const current = await one('SELECT completed FROM planner_events WHERE id=?', [id]);
  if (!current) return notFound(res);
  await run('UPDATE planner_events SET event_date=?,subject=?,topic=?,hours=?,priority=?,note=?,link_url=?,start_time=?,end_time=?,session_type=? WHERE id=?', [date, text(p.subject), text(p.topic), hours, clamp(Math.floor(number(p.priority, 2)), 1, 3), text(p.note), linkUrl, startTime, endTime, sessionType, id]);
  if (current.completed) {
    await savePlannerCompletion(id, true);
    await run('UPDATE daily_logs SET subject=?,topic=?,hours=?,session_type=? WHERE source_event_id=?', [text(p.subject), text(p.topic), hours, sessionType, id]);
  }
  res.json(await one('SELECT * FROM planner_events WHERE id=?', [id]));
}));
app.patch('/api/planner-events/:id', asyncRoute(async (req, res) => {
  const event = await savePlannerCompletion(number(req.params.id), Boolean(req.body.completed));
  if (!event) return notFound(res);
  res.json(event);
}));
app.delete('/api/planner-events/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM planner_events WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

app.get('/api/topic-deadlines', asyncRoute(async (req, res) => res.json(await all('SELECT * FROM topic_deadlines ORDER BY completed ASC,deadline ASC,id DESC'))));
app.post('/api/topic-deadlines', asyncRoute(async (req, res) => {
  const p = req.body; const subject = text(p.subject); const topic = text(p.topic); const deadline = text(p.deadline); const startDate = text(p.startDate) || null;
  if (!subject || !topic || !validateDate(deadline) || (startDate && !validateDate(startDate)) || (startDate && startDate > deadline)) return res.status(400).json({ message: 'Enter a subject, topic, and valid deadline range.' });
  const now = new Date().toISOString();
  const existing = await one('SELECT id FROM topic_deadlines WHERE subject=? AND topic=?', [subject, topic]);
  if (existing) await run('UPDATE topic_deadlines SET deadline=?,start_date=?,notes=?,completed=?,updated_date=? WHERE id=?', [deadline, startDate, text(p.notes), p.completed ? 1 : 0, now, existing.id]);
  else await run('INSERT INTO topic_deadlines (subject,topic,deadline,start_date,notes,completed,created_date,updated_date) VALUES (?,?,?,?,?,?,?,?)', [subject, topic, deadline, startDate, text(p.notes), p.completed ? 1 : 0, now, now]);
  const row = await one('SELECT * FROM topic_deadlines WHERE subject=? AND topic=?', [subject, topic]);
  res.status(existing ? 200 : 201).json(row);
}));
app.put('/api/topic-deadlines/:id', asyncRoute(async (req, res) => {
  const p = req.body; const id = number(req.params.id); const subject = text(p.subject); const topic = text(p.topic); const deadline = text(p.deadline); const startDate = text(p.startDate) || null;
  if (!subject || !topic || !validateDate(deadline) || (startDate && !validateDate(startDate)) || (startDate && startDate > deadline)) return res.status(400).json({ message: 'Enter a subject, topic, and valid deadline range.' });
  const current = await one('SELECT id FROM topic_deadlines WHERE id=?', [id]);
  if (!current) return notFound(res);
  const duplicate = await one('SELECT id FROM topic_deadlines WHERE subject=? AND topic=? AND id<>?', [subject, topic, id]);
  if (duplicate) return res.status(409).json({ message: 'A deadline for this subject and topic already exists.' });
  await run('UPDATE topic_deadlines SET subject=?,topic=?,deadline=?,start_date=?,notes=?,updated_date=? WHERE id=?', [subject, topic, deadline, startDate, text(p.notes), new Date().toISOString(), id]);
  res.json(await one('SELECT * FROM topic_deadlines WHERE id=?', [id]));
}));
app.patch('/api/topic-deadlines/:id', asyncRoute(async (req, res) => {
  const result = await run('UPDATE topic_deadlines SET completed=?,updated_date=? WHERE id=?', [req.body.completed ? 1 : 0, new Date().toISOString(), number(req.params.id)]);
  if (!result.changes) return notFound(res); res.json(await one('SELECT * FROM topic_deadlines WHERE id=?', [number(req.params.id)]));
}));
app.delete('/api/topic-deadlines/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM topic_deadlines WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

function parseLinks(value) { try { return JSON.parse(value || '[]'); } catch { return value ? [value] : []; } }
function noteResponse(row) { return { ...row, youtubeLinks: parseLinks(row.youtube_link), resourceLinks: parseLinks(row.resource_link) }; }
app.get('/api/notes', asyncRoute(async (req, res) => res.json((await all('SELECT * FROM topic_notes ORDER BY updated_date DESC,id DESC')).map(noteResponse))));
app.post('/api/notes', asyncRoute(async (req, res) => {
  const p = req.body; const subject = text(p.subject); const topic = text(p.topic);
  if (!subject || !topic) return res.status(400).json({ message: 'Subject and topic are required.' });
  const now = new Date().toISOString(); const existing = await one('SELECT id,created_date FROM topic_notes WHERE subject=? AND topic=?', [subject, topic]);
  const youtube = JSON.stringify(Array.isArray(p.youtubeLinks) ? p.youtubeLinks.map(text).filter(Boolean) : text(p.youtubeLink) ? [text(p.youtubeLink)] : []);
  const resources = JSON.stringify(Array.isArray(p.resourceLinks) ? p.resourceLinks.map(text).filter(Boolean) : text(p.resourceLink) ? [text(p.resourceLink)] : []);
  if (existing) await run('UPDATE topic_notes SET notes=?,youtube_link=?,resource_link=?,updated_date=? WHERE id=?', [text(p.notes), youtube, resources, now, existing.id]);
  else await run('INSERT INTO topic_notes (subject,topic,notes,youtube_link,resource_link,created_date,updated_date) VALUES (?,?,?,?,?,?,?)', [subject, topic, text(p.notes), youtube, resources, now, now]);
  const row = await one('SELECT * FROM topic_notes WHERE subject=? AND topic=?', [subject, topic]); res.status(existing ? 200 : 201).json(noteResponse(row));
}));
app.put('/api/notes/:id', asyncRoute(async (req, res) => {
  const p = req.body; const subject = text(p.subject); const topic = text(p.topic); const id = number(req.params.id);
  if (!subject || !topic) return res.status(400).json({ message: 'Subject and topic are required.' });
  const existing = await one('SELECT id FROM topic_notes WHERE id=?', [id]);
  if (!existing) return notFound(res);
  const youtube = JSON.stringify(Array.isArray(p.youtubeLinks) ? p.youtubeLinks.map(text).filter(Boolean) : text(p.youtubeLink) ? [text(p.youtubeLink)] : []);
  const resources = JSON.stringify(Array.isArray(p.resourceLinks) ? p.resourceLinks.map(text).filter(Boolean) : text(p.resourceLink) ? [text(p.resourceLink)] : []);
  await run('UPDATE topic_notes SET subject=?,topic=?,notes=?,youtube_link=?,resource_link=?,updated_date=? WHERE id=?', [subject, topic, text(p.notes), youtube, resources, new Date().toISOString(), id]);
  res.json(noteResponse(await one('SELECT * FROM topic_notes WHERE id=?', [id])));
}));
app.delete('/api/notes/:id', asyncRoute(async (req, res) => { const result = await run('DELETE FROM topic_notes WHERE id=?', [number(req.params.id)]); if (!result.changes) return notFound(res); res.status(204).end(); }));

app.get('/api/reports', asyncRoute(async (req, res) => {
  const [logs, tests, practice, focusSessions] = await Promise.all([
    all('SELECT * FROM daily_logs WHERE source_focus_session_id IS NULL ORDER BY date,id'),
    all('SELECT * FROM mock_tests ORDER BY date,id'),
    all('SELECT * FROM practice_tests ORDER BY date,id'),
    all(`SELECT * FROM pomodoro_sessions WHERE session_type = 'focus' AND completed = 1`),
  ]);
  const topicMap = new Map();
  for (const log of logs) {
    if (!log.topic || !number(log.pyqs_attempted)) continue;
    const key = `${log.subject || 'General'}|${log.topic}`; const item = topicMap.get(key) || { subject: log.subject || 'General', topic: log.topic, attempted: 0, correct: 0, hours: 0 };
    item.attempted += number(log.pyqs_attempted); item.correct += number(log.pyqs_correct); item.hours += number(log.hours); topicMap.set(key, item);
  }
  const weakAreas = [...topicMap.values()].map((item) => ({ ...item, accuracy: Number((item.correct / item.attempted * 100).toFixed(1)) })).filter((item) => item.accuracy < 60 && item.attempted >= 3).sort((a, b) => a.accuracy - b.accuracy);
  const subjectMap = new Map();
  for (const log of logs) {
    const subject = log.subject || 'General'; const item = subjectMap.get(subject) || { subject, hours: 0, focusHours: 0, attempted: 0, correct: 0, sessions: 0, focusSessions: 0 };
    item.hours += number(log.hours); item.attempted += number(log.pyqs_attempted); item.correct += number(log.pyqs_correct); item.sessions += 1; subjectMap.set(subject, item);
  }
  for (const focus of focusSessions) {
    const subject = focus.subject || 'General'; const item = subjectMap.get(subject) || { subject, hours: 0, focusHours: 0, attempted: 0, correct: 0, sessions: 0, focusSessions: 0 };
    item.focusHours = number(item.focusHours) + number(focus.duration_minutes) / 60;
    item.focusSessions = number(item.focusSessions) + 1;
    subjectMap.set(subject, item);
  }
  const subjectSummary = [...subjectMap.values()].map((item) => ({ ...item, accuracy: item.attempted ? Number((item.correct / item.attempted * 100).toFixed(1)) : 0 })).sort((a, b) => a.accuracy - b.accuracy);
  const studyHours = logs.reduce((sum, item) => sum + number(item.hours), 0);
  const focusHours = focusSessions.reduce((sum, item) => sum + number(item.duration_minutes) / 60, 0);
  res.json({ summary: { studyHours: Number(studyHours.toFixed(1)), focusHours: Number(focusHours.toFixed(2)), focusSessions: focusSessions.length, questions: logs.reduce((sum, item) => sum + number(item.pyqs_attempted), 0), averageAccuracy: logs.reduce((sum, item) => sum + number(item.pyqs_attempted), 0) ? Number((logs.reduce((sum, item) => sum + number(item.pyqs_correct), 0) / logs.reduce((sum, item) => sum + number(item.pyqs_attempted), 0) * 100).toFixed(1)) : 0, mockTests: tests.length, practiceTests: practice.length }, subjectSummary, weakAreas, mockTests: tests.slice(-12).reverse().map(mockTestResponse), practiceTests: practice.slice(-12).reverse() });
}));

const frontendDist = path.join(rootDir, 'frontend', 'dist');
if (fs.existsSync(frontendDist)) {
  app.use(express.static(frontendDist));
  app.get('*', (req, res, next) => {
    if (req.path.startsWith('/api')) return next();
    res.sendFile(path.join(frontendDist, 'index.html'));
  });
}

async function bootstrap() {
  try {
    await ensureSchema();
    app.listen(PORT, () => console.log(`GATE CSE Tracker API running at http://localhost:${PORT} (SQLite: ${path.basename(DB_PATH)})`));
  } catch (error) {
    console.error('Failed to initialize SQLite database:', error);
    process.exit(1);
  }
}
bootstrap();
