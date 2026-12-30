import sqlite3
import os
import json
from datetime import datetime

DB_PATH = "gate_cse_tracker.db"


def get_connection():
    """Create a fresh connection to SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables if they don't exist."""
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS daily_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        subject TEXT,
        topic TEXT,
        hours REAL,
        pyqs_attempted INTEGER,
        pyqs_correct INTEGER,
        accuracy REAL,
        difficulty TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS mock_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        score REAL,
        accuracy REAL,
        time_taken REAL,
        weak_subjects TEXT,
        silly_mistakes INTEGER,
        correct_answers INTEGER DEFAULT 0,
        marks_obtained REAL DEFAULT 0,
        wrong_answers INTEGER DEFAULT 0,
        marks_lost REAL DEFAULT 0,
        questions_skipped INTEGER DEFAULT 0,
        time_of_completion TEXT DEFAULT ''
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS practice_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        test_type TEXT,
        series_name TEXT,
        test_name TEXT,
        subject TEXT,
        score REAL,
        max_score REAL,
        accuracy REAL,
        time_taken REAL,
        notes TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS pending_dpps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dpp_name TEXT NOT NULL,
        series_name TEXT DEFAULT '',
        subject TEXT DEFAULT 'Mixed / Full Syllabus',
        due_date TEXT,
        notes TEXT DEFAULT '',
        completed INTEGER DEFAULT 0,
        created_date TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS topic_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT,
        topic TEXT,
        notes TEXT,
        youtube_link TEXT,
        resource_link TEXT,
        created_date TEXT,
        updated_date TEXT
    )""")

    # Legacy study_schedule (kept for Study Schedule AI page)
    c.execute("""CREATE TABLE IF NOT EXISTS study_schedule (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week_start TEXT,
        day TEXT,
        subject TEXT,
        planned_hours REAL,
        priority INTEGER,
        reason TEXT,
        completed INTEGER DEFAULT 0
    )""")

    # New planner_events table with real calendar dates
    c.execute("""CREATE TABLE IF NOT EXISTS planner_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_date TEXT,
        subject TEXT,
        topic TEXT,
        hours REAL,
        priority INTEGER DEFAULT 2,
        note TEXT,
        completed INTEGER DEFAULT 0
    )""")

    # App settings table
    c.execute("""CREATE TABLE IF NOT EXISTS app_settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )""")

    # Topic completion targets
    c.execute("""CREATE TABLE IF NOT EXISTS topic_deadlines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        deadline TEXT NOT NULL,
        start_date TEXT DEFAULT NULL,
        notes TEXT DEFAULT '',
        completed INTEGER DEFAULT 0,
        created_date TEXT,
        updated_date TEXT,
        UNIQUE(subject, topic)
    )""")

    # Pomodoro sessions table
    c.execute("""CREATE TABLE IF NOT EXISTS pomodoro_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        session_type TEXT,
        duration_minutes INTEGER,
        subject TEXT,
        completed INTEGER DEFAULT 1
    )""")

    conn.commit()

    # Safe migration: add source_event_id column if it doesn't exist yet
    try:
        c.execute("ALTER TABLE daily_logs ADD COLUMN source_event_id INTEGER DEFAULT NULL")
        conn.commit()
    except Exception:
        pass  # Column already exists

    try:
        c.execute("ALTER TABLE pomodoro_sessions ADD COLUMN topic TEXT DEFAULT ''")
        conn.commit()
    except Exception:
        pass  # Column already exists

    try:
        c.execute("ALTER TABLE topic_deadlines ADD COLUMN start_date TEXT DEFAULT NULL")
        conn.commit()
    except Exception:
        pass  # Column already exists

    for column_name, column_sql in [
        ("correct_answers", "INTEGER DEFAULT 0"),
        ("marks_obtained", "REAL DEFAULT 0"),
        ("wrong_answers", "INTEGER DEFAULT 0"),
        ("marks_lost", "REAL DEFAULT 0"),
        ("questions_skipped", "INTEGER DEFAULT 0"),
        ("time_of_completion", "TEXT DEFAULT ''"),
    ]:
        try:
            c.execute(f"ALTER TABLE mock_tests ADD COLUMN {column_name} {column_sql}")
            conn.commit()
        except Exception:
            pass

    # Split legacy Maths deadlines across the two GATE maths categories.
    c.execute("""INSERT OR IGNORE INTO topic_deadlines
                 (subject, topic, deadline, start_date, notes, completed, created_date, updated_date)
                 SELECT 'Aptitude Maths', topic, deadline, start_date, notes, completed, created_date, updated_date
                 FROM topic_deadlines WHERE subject = 'Maths'""")
    c.execute("""INSERT OR IGNORE INTO topic_deadlines
                 (subject, topic, deadline, start_date, notes, completed, created_date, updated_date)
                 SELECT 'Engineering Maths', topic, deadline, start_date, notes, completed, created_date, updated_date
                 FROM topic_deadlines WHERE subject = 'Maths'""")
    c.execute("DELETE FROM topic_deadlines WHERE subject = 'Maths'")
    conn.commit()

    conn.close()


# ==================== DAILY LOGS ====================

def add_daily_log(date, subject, topic, hours, pyqs_attempted, pyqs_correct, difficulty, source_event_id=None):
    """Add daily study log."""
    accuracy = (pyqs_correct / pyqs_attempted * 100) if pyqs_attempted > 0 else 0

    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO daily_logs
                 (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty, source_event_id)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty, source_event_id))
    conn.commit()
    conn.close()


def update_daily_log(log_id, date, subject, topic, hours, pyqs_attempted, pyqs_correct, difficulty):
    """Update an existing daily study log and recalculate accuracy."""
    accuracy = (pyqs_correct / pyqs_attempted * 100) if pyqs_attempted > 0 else 0

    conn = get_connection()
    c = conn.cursor()
    c.execute("""UPDATE daily_logs
                 SET date = ?, subject = ?, topic = ?, hours = ?,
                     pyqs_attempted = ?, pyqs_correct = ?, accuracy = ?, difficulty = ?
                 WHERE id = ?""",
              (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty, log_id))
    conn.commit()
    conn.close()


def get_all_daily_logs():
    """Fetch all daily logs."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM daily_logs ORDER BY date DESC")
    data = c.fetchall()
    conn.close()
    return data


def delete_log(log_id):
    """Delete a daily log."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM daily_logs WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()


def add_daily_log_from_event(event_id, event_date, subject, topic, hours,
                              pyqs_attempted=0, pyqs_correct=0, difficulty="Medium"):
    """Create a daily log entry linked to a planner event. Returns the new log id."""
    accuracy = (pyqs_correct / pyqs_attempted * 100) if pyqs_attempted > 0 else 0
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO daily_logs
                 (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty, source_event_id)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (str(event_date), subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty, event_id))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return new_id


def get_log_by_event_id(event_id):
    """Fetch the daily log entry linked to a planner event (if any)."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM daily_logs WHERE source_event_id = ?", (event_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_log_by_event_id(event_id):
    """Remove the auto-created daily log linked to a planner event."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM daily_logs WHERE source_event_id = ?", (event_id,))
    conn.commit()
    conn.close()


# ==================== MOCK TESTS ====================

def add_mock_test(date, score, accuracy, time_taken, weak_subjects, silly_mistakes,
                 correct_answers=0, marks_obtained=0, wrong_answers=0,
                 marks_lost=0, questions_skipped=0, time_of_completion=""):
    """Add mock test record."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO mock_tests
                 (date, score, accuracy, time_taken, weak_subjects, silly_mistakes,
                  correct_answers, marks_obtained, wrong_answers, marks_lost,
                  questions_skipped, time_of_completion)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (date, score, accuracy, time_taken, weak_subjects, silly_mistakes,
               correct_answers, marks_obtained, wrong_answers, marks_lost,
               questions_skipped, time_of_completion))
    conn.commit()
    conn.close()


def get_all_mock_tests():
    """Fetch all mock tests."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM mock_tests ORDER BY date DESC")
    data = c.fetchall()
    conn.close()
    return data


def delete_mock_test(test_id):
    """Delete a mock test."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM mock_tests WHERE id = ?", (test_id,))
    conn.commit()
    conn.close()


# ==================== PRACTICE TESTS ====================

def add_practice_test(date, test_type, series_name, test_name, subject, score, max_score, time_taken, notes):
    """Add a DPP or individual test-series attempt."""
    accuracy = (score / max_score * 100) if max_score > 0 else 0
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO practice_tests
                 (date, test_type, series_name, test_name, subject, score, max_score, accuracy, time_taken, notes)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (date, test_type, series_name, test_name, subject, score, max_score, accuracy, time_taken, notes))
    conn.commit()
    conn.close()


def get_all_practice_tests():
    """Fetch DPP and individual test-series attempts."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM practice_tests ORDER BY date DESC, id DESC")
    data = c.fetchall()
    conn.close()
    return data


def update_practice_test(test_id, date, test_type, series_name, test_name, subject, score, max_score, time_taken, notes):
    """Update a DPP or individual test-series attempt."""
    accuracy = (score / max_score * 100) if max_score > 0 else 0
    conn = get_connection()
    c = conn.cursor()
    c.execute("""UPDATE practice_tests SET date = ?, test_type = ?, series_name = ?, test_name = ?,
                 subject = ?, score = ?, max_score = ?, accuracy = ?, time_taken = ?, notes = ?
                 WHERE id = ?""",
              (date, test_type, series_name, test_name, subject, score, max_score, accuracy, time_taken, notes, test_id))
    conn.commit()
    conn.close()


def delete_practice_test(test_id):
    """Delete a DPP or individual test-series attempt."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM practice_tests WHERE id = ?", (test_id,))
    conn.commit()
    conn.close()


# ==================== PENDING DPPs ====================

def add_pending_dpp(dpp_name, series_name, subject, due_date, notes):
    """Add a DPP that still needs to be completed."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO pending_dpps
                 (dpp_name, series_name, subject, due_date, notes, created_date)
                 VALUES (?, ?, ?, ?, ?, ?)""",
              (dpp_name, series_name, subject, due_date, notes, datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()


def get_all_pending_dpps():
    """Fetch pending and completed DPP reminders."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM pending_dpps ORDER BY completed ASC, due_date ASC, id DESC")
    data = c.fetchall()
    conn.close()
    return data


def set_pending_dpp_completed(dpp_id, completed):
    """Mark a pending DPP as complete or incomplete."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE pending_dpps SET completed = ? WHERE id = ?", (int(completed), dpp_id))
    conn.commit()
    conn.close()


def delete_pending_dpp(dpp_id):
    """Delete a pending DPP reminder."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM pending_dpps WHERE id = ?", (dpp_id,))
    conn.commit()
    conn.close()


# ==================== NOTES & RESOURCES ====================

def add_note(subject, topic, notes, youtube_links=None, resource_links=None):
    """Add or update a note for a topic."""
    if youtube_links is None:
        youtube_links = []
    if resource_links is None:
        resource_links = []

    youtube_json = json.dumps(youtube_links) if youtube_links else "[]"
    resource_json = json.dumps(resource_links) if resource_links else "[]"

    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT id FROM topic_notes WHERE subject = ? AND topic = ?", (subject, topic))
    existing = c.fetchone()

    if existing:
        c.execute("""UPDATE topic_notes
                     SET notes = ?, youtube_link = ?, resource_link = ?, updated_date = ?
                     WHERE subject = ? AND topic = ?""",
                  (notes, youtube_json, resource_json, str(datetime.now()), subject, topic))
    else:
        c.execute("""INSERT INTO topic_notes
                     (subject, topic, notes, youtube_link, resource_link, created_date, updated_date)
                     VALUES (?, ?, ?, ?, ?, ?, ?)""",
                  (subject, topic, notes, youtube_json, resource_json, str(datetime.now()), str(datetime.now())))

    conn.commit()
    conn.close()


def get_note(subject, topic):
    """Get note for a specific topic."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM topic_notes WHERE subject = ? AND topic = ?", (subject, topic))
    data = c.fetchone()
    conn.close()

    if data:
        data_dict = dict(data)
        try:
            data_dict['youtube_link'] = json.loads(data_dict.get('youtube_link', '[]') or '[]')
            data_dict['resource_link'] = json.loads(data_dict.get('resource_link', '[]') or '[]')
        except json.JSONDecodeError:
            data_dict['youtube_link'] = []
            data_dict['resource_link'] = []
        return data_dict
    return data


def get_all_notes(subject=None):
    """Get all notes, optionally filtered by subject."""
    conn = get_connection()
    c = conn.cursor()

    if subject:
        c.execute("SELECT * FROM topic_notes WHERE subject = ? ORDER BY updated_date DESC", (subject,))
    else:
        c.execute("SELECT * FROM topic_notes ORDER BY updated_date DESC")

    data = c.fetchall()
    conn.close()

    parsed_notes = []
    for note in data:
        note_dict = dict(note)
        try:
            note_dict['youtube_link'] = json.loads(note_dict.get('youtube_link', '[]') or '[]')
            note_dict['resource_link'] = json.loads(note_dict.get('resource_link', '[]') or '[]')
        except json.JSONDecodeError:
            note_dict['youtube_link'] = []
            note_dict['resource_link'] = []
        parsed_notes.append(note_dict)

    return parsed_notes


def delete_note(subject, topic):
    """Delete a note."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM topic_notes WHERE subject = ? AND topic = ?", (subject, topic))
    conn.commit()
    conn.close()


# ==================== LEGACY STUDY SCHEDULE ====================

def add_schedule(week_start, day, subject, planned_hours, priority, reason):
    """Add a study schedule entry."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO study_schedule
                 (week_start, day, subject, planned_hours, priority, reason, completed)
                 VALUES (?, ?, ?, ?, ?, ?, 0)""",
              (week_start, day, subject, planned_hours, priority, reason))
    conn.commit()
    conn.close()


def get_schedule(week_start):
    """Get schedule for a specific week."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM study_schedule WHERE week_start = ? ORDER BY day", (week_start,))
    data = c.fetchall()
    conn.close()
    return data


def clear_schedule(week_start):
    """Clear all entries for a week."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM study_schedule WHERE week_start = ?", (week_start,))
    conn.commit()
    conn.close()


def mark_schedule_complete(schedule_id):
    """Mark a schedule entry as complete."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE study_schedule SET completed = 1 WHERE id = ?", (schedule_id,))
    conn.commit()
    conn.close()


def set_schedule_completion(schedule_id, completed):
    """Set the completion state of a planned session."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE study_schedule SET completed = ? WHERE id = ?", (int(completed), schedule_id))
    conn.commit()
    conn.close()


def delete_schedule(schedule_id):
    """Delete one planned session."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM study_schedule WHERE id = ?", (schedule_id,))
    conn.commit()
    conn.close()


# ==================== PLANNER EVENTS (NEW) ====================

def add_planner_event(event_date, subject, topic, hours, priority, note):
    """Add a new planner event with a real calendar date."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO planner_events
                 (event_date, subject, topic, hours, priority, note, completed)
                 VALUES (?, ?, ?, ?, ?, ?, 0)""",
              (str(event_date), subject, topic, hours, priority, note))
    conn.commit()
    conn.close()


def get_planner_events_for_week(start_date, end_date):
    """Get all planner events between two dates (inclusive)."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT * FROM planner_events
                 WHERE event_date BETWEEN ? AND ?
                 ORDER BY event_date, priority, id""",
              (str(start_date), str(end_date)))
    data = c.fetchall()
    conn.close()
    return data


def get_all_planner_events():
    """Fetch all planner events for calendar and search views."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM planner_events ORDER BY event_date, priority, id")
    data = c.fetchall()
    conn.close()
    return data


def get_completed_planner_event_dates():
    """Return a list of ISO date strings for every day that has at least one completed planner event.
    These dates count toward the study streak even if no daily_log entry was created."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT DISTINCT event_date FROM planner_events WHERE completed = 1")
    rows = c.fetchall()
    conn.close()
    return [row["event_date"] for row in rows]


def set_planner_event_completion(event_id, completed):
    """Toggle completion state of a planner event."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE planner_events SET completed = ? WHERE id = ?", (int(completed), event_id))
    conn.commit()
    conn.close()


def delete_planner_event(event_id):
    """Delete a planner event."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM planner_events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()


# ==================== APP SETTINGS ====================

def get_setting(key, default=None):
    """Get an app setting by key."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
    row = c.fetchone()
    conn.close()
    return row['value'] if row else default


def set_setting(key, value):
    """Set (upsert) an app setting."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()


# ==================== TOPIC DEADLINES ====================

def get_defined_topics():
    """Return the unique topics already used anywhere in the tracker."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT subject, topic FROM daily_logs
                 WHERE TRIM(COALESCE(topic, '')) <> ''
                 UNION
                 SELECT subject, topic FROM topic_notes
                 WHERE TRIM(COALESCE(topic, '')) <> ''
                 UNION
                 SELECT subject, topic FROM planner_events
                 WHERE TRIM(COALESCE(topic, '')) <> ''
                 UNION
                 SELECT subject, topic FROM topic_deadlines
                 WHERE TRIM(COALESCE(topic, '')) <> ''
                 ORDER BY subject, topic""")
    data = c.fetchall()
    conn.close()
    return data


def get_all_topic_deadlines():
    """Fetch all saved topic deadlines, ordered by target date."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT * FROM topic_deadlines
                 ORDER BY deadline, subject, topic""")
    data = c.fetchall()
    conn.close()
    return data


def upsert_topic_deadline(subject, topic, deadline, notes="", completed=False, start_date=None):
    """Create or update a deadline for one subject/topic pair."""
    now = datetime.now().isoformat(timespec="seconds")
    start_date = str(start_date or datetime.now().date())
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO topic_deadlines
                 (subject, topic, deadline, start_date, notes, completed, created_date, updated_date)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                 ON CONFLICT(subject, topic) DO UPDATE SET
                   deadline = excluded.deadline,
                   start_date = excluded.start_date,
                   notes = excluded.notes,
                   completed = excluded.completed,
                   updated_date = excluded.updated_date""",
              (subject, topic, str(deadline), start_date, notes.strip(), int(completed), now, now))
    conn.commit()
    conn.close()


def delete_topic_deadline(deadline_id):
    """Remove a saved deadline without removing the underlying topic."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM topic_deadlines WHERE id = ?", (deadline_id,))
    conn.commit()
    conn.close()


# ==================== POMODORO ====================

def log_pomodoro(date, session_type, duration_minutes, subject, topic=""):
    """Log a completed pomodoro session."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO pomodoro_sessions
                 (date, session_type, duration_minutes, subject, topic, completed)
                 VALUES (?, ?, ?, ?, ?, 1)""",
              (str(date), session_type, duration_minutes, subject, topic.strip()))
    conn.commit()
    conn.close()


def get_all_pomodoro_sessions():
    """Fetch all completed focus sessions, newest first."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT id, date, session_type, duration_minutes, subject, topic, completed
                 FROM pomodoro_sessions
                 WHERE session_type = 'focus'
                 ORDER BY date DESC, id DESC""")
    data = c.fetchall()
    conn.close()
    return data


def update_pomodoro_session(session_id, session_date, duration_minutes, subject, topic):
    """Update a completed focus session."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""UPDATE pomodoro_sessions
                 SET date = ?, duration_minutes = ?, subject = ?, topic = ?
                 WHERE id = ? AND session_type = 'focus'""",
              (str(session_date), duration_minutes, subject, topic.strip(), session_id))
    conn.commit()
    conn.close()


def delete_pomodoro_session(session_id):
    """Delete one completed focus session."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM pomodoro_sessions WHERE id = ? AND session_type = 'focus'", (session_id,))
    conn.commit()
    conn.close()


def get_pomodoro_today():
    """Get today's pomodoro count."""
    today = str(datetime.now().date())
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) as cnt FROM pomodoro_sessions WHERE date = ? AND session_type = 'focus'", (today,))
    row = c.fetchone()
    conn.close()
    return row['cnt'] if row else 0
