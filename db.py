import psycopg2
import streamlit as st
from datetime import datetime


def get_connection():
    """Create a fresh connection to Supabase PostgreSQL."""
    try:
        cfg = st.secrets["supabase"]
        conn = psycopg2.connect(
            host=cfg["host"],
            port=cfg["port"],
            dbname=cfg["dbname"],
            user=cfg["user"],
            password=cfg["password"],
            sslmode="require"
        )
        return conn
    except Exception as e:
        st.error(f"❌ Database connection failed: {e}")
        st.stop()




def init_db():
    """Initialize database tables if they don't exist."""
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS daily_logs (
        id SERIAL PRIMARY KEY,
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
        id SERIAL PRIMARY KEY,
        date TEXT,
        score REAL,
        accuracy REAL,
        time_taken REAL,
        weak_subjects TEXT,
        silly_mistakes INTEGER
    )""")

    conn.commit()
    conn.close()


def add_daily_log(date, subject, topic, hours, pyqs_attempted, pyqs_correct, difficulty):
    """Add daily study log."""
    accuracy = (pyqs_correct / pyqs_attempted * 100) if pyqs_attempted > 0 else 0

    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO daily_logs
                 (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
              (date, subject, topic, hours, pyqs_attempted, pyqs_correct, accuracy, difficulty))
    conn.commit()
    conn.close()


def add_mock_test(date, score, accuracy, time_taken, weak_subjects, silly_mistakes):
    """Add mock test record."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO mock_tests
                 (date, score, accuracy, time_taken, weak_subjects, silly_mistakes)
                 VALUES (%s, %s, %s, %s, %s, %s)""",
              (date, score, accuracy, time_taken, weak_subjects, silly_mistakes))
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


def get_all_mock_tests():
    """Fetch all mock tests."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM mock_tests ORDER BY date DESC")
    data = c.fetchall()
    conn.close()
    return data


def delete_log(log_id):
    """Delete a daily log."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM daily_logs WHERE id = %s", (log_id,))
    conn.commit()
    conn.close()


def delete_mock_test(test_id):
    """Delete a mock test."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM mock_tests WHERE id = %s", (test_id,))
    conn.commit()
    conn.close()
