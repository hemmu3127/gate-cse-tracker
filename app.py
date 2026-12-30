import sys
import os
import html as _html
import calendar as pycalendar
import re
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
import random

from db import *
from study_scheduler import StudyScheduler
from report_generator import ReportGenerator
from study_metrics import calculate_streak

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="GATE CSE Tracker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
SUBJECTS = ["Maths", "DBMS", "OS", "CN", "DS", "Algo", "C", "Digital Logic", "COA", "TOC", "Compiler"]
DEADLINE_SUBJECTS = ["Aptitude Maths", "Engineering Maths"] + [subject for subject in SUBJECTS if subject != "Maths"]
DIFFICULTY = ["Easy", "Medium", "Hard"]
DAILY_GOAL_HOURS = 8.0
FOCUS_DURATIONS = [30, 60, 90, 120, 180]

CHART_COLORS = ["#7c3aed", "#06b6d4", "#22c55e", "#f59e0b", "#ef4444",
                "#ec4899", "#8b5cf6", "#14b8a6", "#f97316", "#84cc16"]

SUBJECT_COLORS = {s: CHART_COLORS[i % len(CHART_COLORS)] for i, s in enumerate(SUBJECTS)}

MOTIVATIONAL_QUOTES = [
    "Every hour of focused study brings you closer to AIR 1. 🎯",
    "The rank you want is built in the hours no one sees. 💪",
    "Consistency beats intensity. Show up every day. 🔥",
    "GATE is a marathon, not a sprint. Pace yourself wisely. 🏃",
    "Hard work today, AIR tomorrow. Keep grinding! ⚡",
    "Small daily improvements are the key to staggering long-term results. 📈",
    "You don't rise to the level of your goals, you fall to the level of your systems. 🧠",
    "The expert was once a beginner. Every master was once a disaster. 🌟",
    "Don't count the days, make the days count! ✨",
    "Success is the sum of small efforts repeated day in and day out. 🎖️",
]

# ─────────────────────────────────────────────
#  GLOBAL CSS — DARK GLASSMORPHISM THEME
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=Sora:wght@600;700;800&display=swap');

:root {
    --bg: #0d1117;
    --bg2: #080d14;
    --surface: #161b22;
    --surface2: #1c2333;
    --surface3: #21262d;
    --glass: rgba(255,255,255,0.04);
    --glass2: rgba(255,255,255,0.07);
    --border: rgba(255,255,255,0.08);
    --border2: rgba(255,255,255,0.14);
    --accent: #7c3aed;
    --accent-light: #a78bfa;
    --accent-glow: rgba(124,58,237,0.3);
    --accent2: #06b6d4;
    --accent2-glow: rgba(6,182,212,0.25);
    --green: #22c55e;
    --green-dim: rgba(34,197,94,0.12);
    --red: #ef4444;
    --red-dim: rgba(239,68,68,0.12);
    --yellow: #f59e0b;
    --yellow-dim: rgba(245,158,11,0.12);
    --text: #f0f6fc;
    --text2: #c9d1d9;
    --muted: #8b949e;
    --muted2: #6e7681;
    --radius: 12px;
    --radius-sm: 8px;
    --radius-lg: 16px;
    --shadow: 0 8px 32px rgba(0,0,0,0.5);
    --shadow-sm: 0 2px 12px rgba(0,0,0,0.4);
    --shadow-accent: 0 4px 24px rgba(124,58,237,0.25);
}

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text);
    -webkit-font-smoothing: antialiased;
}

h1 { font-family: 'Sora', sans-serif !important; font-size: 2rem !important; font-weight: 800 !important; letter-spacing: -0.02em; color: var(--text) !important; }
h2 { font-family: 'Sora', sans-serif !important; font-size: 1.35rem !important; font-weight: 700 !important; color: var(--text) !important; }
h3 { font-family: 'Sora', sans-serif !important; font-size: 1.05rem !important; font-weight: 600 !important; color: var(--text) !important; }

/* ── App Background ── */
.stApp { background: var(--bg) !important; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1440px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] section { padding-top: 1rem; }
[data-testid="stSidebar"] h1 { color: var(--text) !important; font-size: 1.2rem !important; margin-bottom: 0.5rem; }
[data-testid="stSidebar"] label { color: var(--text2) !important; font-size: 0.82rem !important; }
[data-testid="stSidebar"] p { color: var(--muted) !important; font-size: 0.8rem !important; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: var(--radius-sm) !important;
    padding: 0.45rem 0.7rem !important;
    color: var(--muted) !important;
    transition: all 0.15s ease;
    font-size: 0.85rem !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: var(--glass2) !important;
    color: var(--text) !important;
}

/* ── Metric Cards ── */
[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 16px 20px !important;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
}
[data-testid="stMetric"]:hover {
    border-color: var(--border2) !important;
    box-shadow: var(--shadow-sm);
    transform: translateY(-2px);
}
[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
[data-testid="stMetricValue"] {
    color: var(--text) !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricDelta"] { font-size: 0.78rem !important; font-weight: 500 !important; }

/* ── Buttons ── */
.stButton > button {
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    border-radius: var(--radius-sm) !important;
    transition: all 0.2s ease !important;
    font-size: 0.875rem !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--accent) 0%, #4f46e5 100%) !important;
    border: none !important;
    color: white !important;
    box-shadow: 0 2px 16px var(--accent-glow) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 24px var(--accent-glow) !important;
}
.stButton > button[kind="secondary"],
.stButton > button:not([kind]) {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text2) !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button:not([kind]):hover {
    border-color: var(--border2) !important;
    color: var(--text) !important;
    background: var(--surface3) !important;
}

/* ── Form Inputs ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea > div > div > textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px var(--accent-glow) !important;
}
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
}
.stSelectbox svg, .stMultiSelect svg { fill: var(--muted) !important; }
[data-baseweb="select"] { background: var(--surface) !important; }
[data-baseweb="popover"] { background: var(--surface2) !important; border: 1px solid var(--border) !important; }
[data-baseweb="menu"] { background: var(--surface2) !important; }
[data-baseweb="option"] { color: var(--text2) !important; }
[data-baseweb="option"]:hover { background: var(--glass2) !important; }

/* ── Containers ── */
[data-testid="stContainer"][data-border="true"] {
    background: var(--glass) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    backdrop-filter: blur(8px);
}

/* ── Dataframes ── */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden;
}
.dvn-scroller { background: var(--surface) !important; }

/* ── Tabs ── */
[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 1px solid var(--border) !important;
    gap: 4px;
}
[data-testid="stTabs"] [role="tab"] {
    color: var(--muted) !important;
    font-weight: 500 !important;
    font-size: 0.875rem !important;
    padding: 0.5rem 1rem !important;
    border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
    transition: all 0.15s !important;
}
[data-testid="stTabs"] [role="tab"]:hover { color: var(--text) !important; background: var(--glass) !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: var(--accent-light) !important;
    border-bottom: 2px solid var(--accent) !important;
}

/* ── Expanders ── */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    background: var(--glass) !important;
}
[data-testid="stExpander"] summary { color: var(--text2) !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* ── Progress Bars ── */
[data-testid="stProgress"] > div { background: var(--surface3) !important; border-radius: 100px; height: 6px !important; }
[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, var(--accent), var(--accent2)) !important;
    border-radius: 100px;
}

/* ── Alerts ── */
[data-testid="stAlert"] { border-radius: var(--radius) !important; }
div[data-testid="stInfo"] { background: rgba(6,182,212,0.08) !important; border-left-color: var(--accent2) !important; }
div[data-testid="stSuccess"] { background: var(--green-dim) !important; border-left-color: var(--green) !important; }
div[data-testid="stWarning"] { background: var(--yellow-dim) !important; border-left-color: var(--yellow) !important; }
div[data-testid="stError"] { background: var(--red-dim) !important; border-left-color: var(--red) !important; }

/* ── Checkboxes ── */
[data-testid="stCheckbox"] span { color: var(--text2) !important; }
[data-testid="stCheckbox"] input[type="checkbox"]:checked + span { color: var(--text) !important; }

/* ── Date Input ── */
[data-testid="stDateInput"] input { background: var(--surface) !important; border: 1px solid var(--border) !important; color: var(--text) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--surface3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--muted2); }

/* ── Custom Components ── */
.streak-banner {
    background: linear-gradient(135deg, #1a0533 0%, #0a1628 50%, #031220 100%);
    border: 1px solid rgba(124,58,237,0.35);
    border-radius: var(--radius-lg);
    padding: 22px 28px;
    margin-bottom: 1.5rem;
    box-shadow: 0 0 40px rgba(124,58,237,0.12), inset 0 1px 0 rgba(255,255,255,0.05);
    display: flex;
    align-items: center;
    gap: 20px;
}
.streak-banner .flame { font-size: 3rem; line-height: 1; }
.streak-banner .count { font-family: 'Sora', sans-serif; font-size: 2.8rem; font-weight: 800; color: #a78bfa; line-height: 1; }
.streak-banner .label { color: var(--muted); font-size: 0.85rem; letter-spacing: 0.08em; text-transform: uppercase; margin-top: 3px; }
.streak-banner .quote { color: var(--text2); font-size: 0.875rem; font-style: italic; margin-top: 6px; line-height: 1.5; }

.kpi-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 22px;
    transition: all 0.2s ease;
    height: 100%;
}
.kpi-card:hover { border-color: var(--border2); box-shadow: var(--shadow-sm); transform: translateY(-2px); }
.kpi-card .icon { font-size: 1.5rem; margin-bottom: 8px; }
.kpi-card .value { font-family: 'Sora', sans-serif; font-size: 1.8rem; font-weight: 700; color: var(--text); line-height: 1.1; }
.kpi-card .label { color: var(--muted); font-size: 0.75rem; font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase; margin-top: 4px; }
.kpi-card .delta { font-size: 0.78rem; margin-top: 6px; }
.delta-up { color: var(--green); }
.delta-down { color: var(--red); }
.delta-neutral { color: var(--muted); }

.kanban-column-header {
    padding: 10px 14px 8px;
    border-radius: var(--radius-sm) var(--radius-sm) 0 0;
    margin-bottom: 8px;
    border-bottom: 2px solid var(--border);
}
.kanban-column-header.today { border-bottom-color: var(--accent) !important; }
.kanban-col-date { font-size: 0.7rem; color: var(--muted); font-weight: 400; margin-top: 1px; }
.kanban-col-day { font-family: 'Sora', sans-serif; font-size: 0.95rem; font-weight: 700; color: var(--text); }
.kanban-col-hours { font-size: 0.72rem; color: var(--muted); margin-top: 2px; }

.kanban-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 6px;
    transition: all 0.15s ease;
    cursor: default;
}
.kanban-card:hover { border-color: var(--border2); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.kanban-card.done { opacity: 0.5; }
.kanban-card .card-subject { font-size: 0.7rem; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; margin-bottom: 4px; }
.kanban-card .card-topic { font-size: 0.82rem; color: var(--text2); font-weight: 500; margin-bottom: 4px; }
.kanban-card .card-meta { font-size: 0.7rem; color: var(--muted); display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }

.priority-chip { display: inline-block; padding: 1px 7px; border-radius: 100px; font-size: 0.65rem; font-weight: 600; }
.p-high { background: rgba(239,68,68,0.15); color: #fca5a5; border: 1px solid rgba(239,68,68,0.25); }
.p-medium { background: rgba(245,158,11,0.15); color: #fcd34d; border: 1px solid rgba(245,158,11,0.25); }
.p-low { background: rgba(34,197,94,0.15); color: #86efac; border: 1px solid rgba(34,197,94,0.25); }

.section-title {
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin: 1.2rem 0 0.6rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

.pill { display: inline-block; padding: 2px 10px; border-radius: 100px; font-size: 0.7rem; font-weight: 600; letter-spacing: 0.04em; }
.pill-violet { background: rgba(124,58,237,0.18); color: #a78bfa; }
.pill-cyan { background: rgba(6,182,212,0.18); color: #67e8f9; }
.pill-green { background: rgba(34,197,94,0.18); color: #86efac; }
.pill-red { background: rgba(239,68,68,0.18); color: #fca5a5; }
.pill-amber { background: rgba(245,158,11,0.18); color: #fcd34d; }

.countdown-box {
    background: linear-gradient(135deg, #0f0520, #071228);
    border: 1px solid rgba(124,58,237,0.3);
    border-radius: var(--radius);
    padding: 14px 16px;
    text-align: center;
    margin-bottom: 12px;
}
.countdown-days { font-family: 'Sora', sans-serif; font-size: 2rem; font-weight: 800; color: #a78bfa; line-height: 1; }
.countdown-label { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; margin-top: 3px; }

.pomo-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px 16px;
    text-align: center;
    margin-bottom: 12px;
}
.pomo-box.active {
    background: linear-gradient(135deg, rgba(249,115,22,0.14), rgba(124,58,237,0.12));
    border-color: rgba(249,115,22,0.38);
    box-shadow: 0 0 24px rgba(249,115,22,0.1);
}
.pomo-count { font-family: 'Sora', sans-serif; font-size: 1.6rem; font-weight: 700; color: #f97316; line-height: 1; }
.pomo-label { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; margin-top: 3px; }
.pomo-focus { color: var(--text2); font-size: 0.78rem; margin-top: 8px; }
.pomo-focus strong { color: var(--text); }
.pomo-kicker { color: #f97316; font-size: 0.68rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.pomo-hint { color: var(--muted); font-size: 0.72rem; line-height: 1.45; margin: 4px 0 10px; }

/* ── Google Calendar-style Grid ── */
.gcal-wrapper {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    overflow: hidden;
    box-shadow: var(--shadow);
}

/* Month header row */
.gcal-month-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px 12px;
    border-bottom: 1px solid var(--border);
    background: var(--surface2);
}
.gcal-month-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.02em;
}
.gcal-nav-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px; height: 32px;
    border-radius: 50%;
    background: var(--glass);
    border: 1px solid var(--border);
    color: var(--text2);
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.15s;
    text-decoration: none;
    line-height: 1;
}
.gcal-nav-btn:hover { background: var(--glass2); border-color: var(--border2); color: var(--text); }

/* Day-of-week header row */
.gcal-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 0;
    background: var(--border);
}
.gcal-dow {
    background: var(--surface2);
    color: var(--muted);
    font-size: 0.7rem;
    font-weight: 700;
    padding: 8px 4px;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.gcal-dow.weekend { color: var(--accent2); }

/* Day cells */
.gcal-cell {
    background: var(--surface);
    min-height: 130px;
    padding: 6px 6px 8px;
    border-top: 1px solid var(--border);
    border-right: 1px solid var(--border);
    overflow: hidden;
    transition: background 0.15s ease;
    vertical-align: top;
}
.gcal-cell:nth-child(7n) { border-right: none; }
.gcal-cell:hover { background: var(--surface2); }
.gcal-cell.empty-cell { background: var(--bg2); opacity: 0.5; }
.gcal-cell.other-month { opacity: 0.35; }

/* Date number */
.gcal-date-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 26px; height: 26px;
    border-radius: 50%;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text2);
    margin-bottom: 4px;
    line-height: 1;
}
.gcal-date-num.today-num {
    background: var(--accent);
    color: #fff;
    font-weight: 700;
    box-shadow: 0 2px 8px var(--accent-glow);
}
.gcal-date-num.weekend-num { color: var(--accent2); }

/* Event pills — Google Calendar style */
.gcal-pill {
    display: flex;
    align-items: center;
    gap: 4px;
    border-radius: 4px;
    padding: 2px 6px;
    margin: 2px 0;
    font-size: 0.67rem;
    font-weight: 500;
    line-height: 1.4;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: default;
    transition: filter 0.1s;
}
.gcal-pill:hover { filter: brightness(1.15); }
.gcal-pill .pill-icon { flex-shrink: 0; font-size: 0.65rem; }
.gcal-more {
    color: var(--muted);
    font-size: 0.65rem;
    margin-top: 3px;
    padding-left: 4px;
    cursor: pointer;
}
.gcal-more:hover { color: var(--text2); }

/* Legend */
.gcal-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 16px;
    padding: 10px 16px;
    background: var(--surface2);
    border-top: 1px solid var(--border);
}
.gcal-legend-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    color: var(--muted);
    font-size: 0.72rem;
}
.gcal-legend-dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; flex-shrink: 0; }

/* Agenda panel */
.gcal-agenda-header {
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    padding: 14px 0 10px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 10px;
}
.gcal-agenda-card {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 10px 14px;
    margin-bottom: 8px;
    transition: all 0.15s;
}
.gcal-agenda-card:hover { border-color: var(--border2); transform: translateX(2px); }
.gcal-agenda-pill-bar {
    width: 4px;
    border-radius: 2px;
    align-self: stretch;
    flex-shrink: 0;
    min-height: 36px;
}
.gcal-agenda-title { color: var(--text); font-size: 0.85rem; font-weight: 600; margin-bottom: 2px; }
.gcal-agenda-meta { color: var(--muted); font-size: 0.72rem; }
.gcal-agenda-badge {
    padding: 2px 8px;
    border-radius: 100px;
    font-size: 0.65rem;
    font-weight: 600;
    white-space: nowrap;
}

/* Legacy selectors kept for other parts of app */
.calendar-legend { display: flex; flex-wrap: wrap; gap: 8px 14px; margin: 8px 0 12px; }
.calendar-legend-item { color: var(--muted); font-size: 0.74rem; display: inline-flex; align-items: center; gap: 5px; }
.calendar-legend-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.agenda-card { background: var(--surface); border: 1px solid var(--border); border-left: 3px solid; border-radius: var(--radius-sm); padding: 10px 12px; margin-bottom: 7px; }
.agenda-card-title { color: var(--text); font-size: 0.84rem; font-weight: 600; }
.agenda-card-meta { color: var(--muted); font-size: 0.72rem; margin-top: 3px; }

.today-badge {
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    color: white;
    border-radius: 100px;
    padding: 1px 8px;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    display: inline-block;
    margin-left: 6px;
    vertical-align: middle;
}

.week-nav-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    color: var(--text2);
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s;
}
.week-nav-btn:hover { border-color: var(--border2); color: var(--text); }

.heatmap-legend { display: flex; align-items: center; gap: 6px; font-size: 0.72rem; color: var(--muted); }
.heatmap-legend span { width: 12px; height: 12px; border-radius: 2px; display: inline-block; }

.stat-row {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px 18px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.footer { text-align: center; color: var(--muted2); font-size: 0.78rem; margin-top: 2rem; padding: 1rem; border-top: 1px solid var(--border); }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  HELPERS — CHART THEME
# ─────────────────────────────────────────────
def dark_layout(fig, height=350, margin=None, show_legend=True):
    m = margin or dict(t=24, l=10, r=10, b=10)
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c9d1d9", family="Inter, sans-serif", size=11),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", linecolor="rgba(255,255,255,0.08)",
                   tickcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", linecolor="rgba(255,255,255,0.08)",
                   tickcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
        margin=m,
        showlegend=show_legend,
        legend=dict(bgcolor="rgba(22,27,34,0.7)", bordercolor="rgba(255,255,255,0.08)",
                    borderwidth=1, font=dict(size=10)),
    )
    return fig


def create_heatmap_chart(df):
    """GitHub-style 90-day study heatmap."""
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=89)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')

    if not df.empty:
        daily_hours = df.groupby(df["Date"].dt.date)["Hours"].sum()
    else:
        daily_hours = pd.Series(dtype=float)

    dates = [d.date() for d in date_range]
    hours = [float(daily_hours.get(d, 0)) for d in dates]

    first_day = dates[0]
    offset = first_day.weekday()
    padded_dates = [None] * offset + dates
    padded_hours = [0.0] * offset + hours
    while len(padded_dates) % 7 != 0:
        padded_dates.append(None)
        padded_hours.append(0.0)

    n_weeks = len(padded_dates) // 7
    matrix, hover_text = [], []
    for dow in range(7):
        row, hrow = [], []
        for w in range(n_weeks):
            idx = w * 7 + dow
            h = padded_hours[idx] if padded_dates[idx] else None
            d = str(padded_dates[idx]) if padded_dates[idx] else ""
            row.append(h)
            hrow.append(f"{d}: {h:.1f}h" if h is not None else "")
        matrix.append(row)
        hover_text.append(hrow)

    days_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    colorscale = [
        [0.0, "#161b22"],
        [0.01, "#1f2d4a"],
        [0.25, "#3b2e8a"],
        [0.6, "#7c3aed"],
        [1.0, "#c4b5fd"],
    ]

    fig = go.Figure(go.Heatmap(
        z=matrix, text=hover_text,
        colorscale=colorscale, showscale=False,
        hoverongaps=False,
        hovertemplate="%{text}<extra></extra>",
        xgap=3, ygap=3,
        zmin=0, zmax=max(8, max(hours) if hours else 8),
    ))

    # Add month labels as x-axis tick annotations
    month_ticks = []
    month_labels = []
    seen_months = set()
    for w in range(n_weeks):
        # First day of this week column
        first_idx = w * 7
        if first_idx < len(padded_dates) and padded_dates[first_idx]:
            d = padded_dates[first_idx]
            if d.month not in seen_months:
                month_ticks.append(w)
                month_labels.append(d.strftime("%b"))
                seen_months.add(d.month)

    fig.update_layout(
        height=155,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=20, l=32, r=4, b=24),
        xaxis=dict(
            tickvals=month_ticks,
            ticktext=month_labels,
            showgrid=False,
            tickfont=dict(size=9, color="#6e7681"),
            side="bottom",
        ),
        yaxis=dict(
            tickvals=list(range(7)), ticktext=days_labels,
            showgrid=False, tickfont=dict(size=9, color="#6e7681"),
            side="left",
        ),
        font=dict(color="#c9d1d9"),
    )
    return fig


def create_radar_chart(accuracies_dict):
    """Subject accuracy radar chart."""
    subjects = list(accuracies_dict.keys())
    values = [round(v, 1) for v in accuracies_dict.values()]
    if not subjects:
        return go.Figure()

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values + [values[0]],
        theta=subjects + [subjects[0]],
        fill='toself',
        fillcolor='rgba(124,58,237,0.15)',
        line=dict(color='#7c3aed', width=2.5),
        marker=dict(size=5, color='#a78bfa'),
        name="Accuracy %",
    ))
    fig.add_trace(go.Scatterpolar(
        r=[75] * (len(subjects) + 1),
        theta=subjects + [subjects[0]],
        mode='lines',
        line=dict(color='rgba(34,197,94,0.4)', width=1, dash='dash'),
        showlegend=False,
        hoverinfo='skip',
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, 100],
                gridcolor="rgba(255,255,255,0.06)",
                tickfont=dict(size=8, color="#6e7681"),
                tickvals=[25, 50, 75, 100],
            ),
            angularaxis=dict(
                gridcolor="rgba(255,255,255,0.06)",
                tickfont=dict(size=9, color="#c9d1d9"),
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(t=20, l=40, r=40, b=20),
        font=dict(color="#c9d1d9"),
        showlegend=False,
    )
    return fig


def daily_ring_html(hours_today, target=DAILY_GOAL_HOURS):
    """SVG circular progress ring for daily goal."""
    pct = min(1.0, hours_today / target)
    r, cx, cy, sw = 45, 60, 60, 9
    circ = 2 * 3.14159 * r
    dash = pct * circ
    color = "#22c55e" if pct >= 1 else ("#f59e0b" if pct >= 0.5 else "#7c3aed")
    return f"""
    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
      <svg width="120" height="120" viewBox="0 0 120 120">
        <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#1c2333" stroke-width="{sw}"/>
        <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"
          stroke-dasharray="{dash:.1f} {circ:.1f}"
          stroke-dashoffset="{circ/4:.1f}"
          stroke-linecap="round"
          style="transition:stroke-dasharray 0.6s ease;"/>
        <text x="{cx}" y="{cy - 4}" text-anchor="middle" font-family="Sora,sans-serif"
          font-size="14" font-weight="800" fill="{color}">{hours_today:.1f}h</text>
        <text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family="Inter,sans-serif"
          font-size="8" fill="#6e7681">/ {target:.0f}h goal</text>
      </svg>
      <span style="font-size:0.7rem;color:#6e7681;text-transform:uppercase;letter-spacing:0.08em;">Today</span>
    </div>
    """


# ─────────────────────────────────────────────
#  HELPERS — DATE FORMATTING
# ─────────────────────────────────────────────
def _strip_zero(s):
    """Remove leading zero from day number for Windows."""
    import re
    return re.sub(r'(\s)0(\d)', r'\1\2', s)


def fmt_date(d):
    """Human-friendly full date: Today / Yesterday / Tuesday, Sep 5 / Sep 5, 2026"""
    today = datetime.now().date()
    if isinstance(d, str):
        try:
            d = datetime.strptime(d[:10], "%Y-%m-%d").date()
        except Exception:
            return str(d)
    if hasattr(d, 'date'):
        d = d.date()
    delta = (d - today).days
    if delta == 0:
        return "Today"
    elif delta == -1:
        return "Yesterday"
    elif delta == 1:
        return "Tomorrow"
    elif -6 <= delta <= 6:
        return _strip_zero(d.strftime("%A, %b %d"))
    else:
        return _strip_zero(d.strftime("%b %d, %Y"))


def fmt_date_short(d):
    """Short friendly date: Today / Yesterday / Mon, Sep 5"""
    today = datetime.now().date()
    if isinstance(d, str):
        try:
            d = datetime.strptime(d[:10], "%Y-%m-%d").date()
        except Exception:
            return str(d)
    if hasattr(d, 'date'):
        d = d.date()
    delta = (d - today).days
    if delta == 0:
        return "Today"
    elif delta == -1:
        return "Yesterday"
    elif delta == 1:
        return "Tomorrow"
    else:
        return _strip_zero(d.strftime("%b %d"))


def fmt_week_range(monday):
    """Format a week range: Sep 1 – 7, 2026 or Aug 30 – Sep 5, 2026"""
    sunday = monday + timedelta(days=6)
    if monday.month == sunday.month:
        return _strip_zero(f"{monday.strftime('%b %d')} – {sunday.strftime('%d, %Y')}")
    else:
        return _strip_zero(f"{monday.strftime('%b %d')} – {sunday.strftime('%b %d, %Y')}")


def fmt_relative_time(d):
    """For logs: '2 days ago', 'Today', 'Yesterday'"""
    today = datetime.now().date()
    if isinstance(d, str):
        try:
            d = datetime.strptime(d[:10], "%Y-%m-%d").date()
        except Exception:
            return str(d)
    if hasattr(d, 'date'):
        d = d.date()
    delta = (today - d).days
    if delta == 0:
        return "Today"
    elif delta == 1:
        return "Yesterday"
    elif delta <= 7:
        return f"{delta} days ago"
    elif delta <= 30:
        weeks = delta // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} ago"
    else:
        return _strip_zero(d.strftime("%b %d, %Y"))


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎯 GATE CSE Tracker")
    st.markdown("---")

    page = st.radio("Navigate", [
        "🏠 Dashboard",
        "📝 Daily Entry & Deadlines",
        "📈 Study Insights & Subjects",
        "🔎 Global Search",
        "🗓️ Calendar & Planner",
        "📋 Tests & DPP",
        "💾 Notes & Resources",
        "📊 Reports & Weak Areas",
    ], label_visibility="collapsed")

    st.markdown("---")

    # ── GATE Countdown Widget ──
    gate_date_str = get_setting("gate_exam_date", "2027-02-01")
    try:
        gate_date = datetime.strptime(gate_date_str, "%Y-%m-%d").date()
        days_left = (gate_date - datetime.now().date()).days
        gate_date_friendly = gate_date.strftime("%b %d, %Y")
        if days_left > 0:
            weeks_left = days_left // 7
            months_left = days_left // 30
            sub_label = f"{weeks_left}w {days_left % 7}d" if months_left < 3 else f"~{months_left} months"
            st.markdown(f"""
            <div class="countdown-box">
              <div class="countdown-days">{days_left}</div>
              <div class="countdown-label">days to GATE</div>
              <div style="font-size:0.65rem;color:#6e7681;margin-top:4px;">{sub_label} &nbsp;·&nbsp; {gate_date_friendly}</div>
            </div>
            """, unsafe_allow_html=True)
        elif days_left == 0:
            st.markdown(f'<div class="countdown-box"><div class="countdown-days">🎯</div><div class="countdown-label">GATE Day!</div><div style="font-size:0.65rem;color:#6e7681;margin-top:4px;">{gate_date_friendly}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="countdown-box"><div class="countdown-days">✅</div><div class="countdown-label">GATE Completed</div><div style="font-size:0.65rem;color:#6e7681;margin-top:4px;">{gate_date_friendly}</div></div>', unsafe_allow_html=True)
    except Exception:
        pass

    with st.expander("⚙️ Set GATE Date"):
        new_gate_date = st.date_input("GATE Exam Date", value=gate_date, key="gate_date_input")
        if st.button("Save Date", key="save_gate_date"):
            set_setting("gate_exam_date", str(new_gate_date))
            st.rerun()

    st.markdown("---")

    with st.container():
        # ── Focus Session ──
        focus_today = datetime.now().date()
        today_focus_plans = get_planner_events_for_week(focus_today, focus_today)
        next_focus_plan = next((event for event in today_focus_plans if not event["completed"]), None)
        recommended_subject = str(next_focus_plan["subject"]) if next_focus_plan else SUBJECTS[0]
        recommended_topic = str(next_focus_plan["topic"]) if next_focus_plan else ""
        recommended_duration = FOCUS_DURATIONS[0]
        if next_focus_plan:
            planned_minutes = int(float(next_focus_plan["hours"]) * 60)
            recommended_duration = min(
                FOCUS_DURATIONS, key=lambda duration: abs(duration - planned_minutes)
            )

        @st.fragment(run_every="1s")
        def render_focus_session():
            pomo_today = get_pomodoro_today()
            st.markdown(f"""
            <div class="pomo-box">
              <div class="pomo-count">🍅 {pomo_today}</div>
              <div class="pomo-label">focus sessions today</div>
            </div>
            """, unsafe_allow_html=True)

            if "pomo_running" not in st.session_state:
                st.session_state.pomo_running = False
            if "pomo_start" not in st.session_state:
                st.session_state.pomo_start = None
            if "pomo_subject" not in st.session_state:
                st.session_state.pomo_subject = recommended_subject
            if "pomo_topic" not in st.session_state:
                st.session_state.pomo_topic = recommended_topic
            if "pomo_duration" not in st.session_state:
                st.session_state.pomo_duration = recommended_duration
            elif st.session_state.pomo_duration not in FOCUS_DURATIONS:
                st.session_state.pomo_duration = FOCUS_DURATIONS[0]
            if "pomo_elapsed" not in st.session_state:
                st.session_state.pomo_elapsed = 0
            if "pomo_paused" not in st.session_state:
                st.session_state.pomo_paused = False

            if not st.session_state.pomo_running:
                if next_focus_plan:
                    st.markdown(
                        f'<div class="pomo-hint">Suggested next: <strong>{_html.escape(recommended_subject)}</strong>'
                        f' · {_html.escape(recommended_topic or "Planned study block")}'
                        f' · {float(next_focus_plan["hours"]):g}h planned</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        f"▶ Start planned block · {recommended_duration} min",
                        use_container_width=True, key="start_planned_focus"
                    ):
                        st.session_state.pomo_subject = recommended_subject
                        st.session_state.pomo_topic = recommended_topic
                        st.session_state.pomo_duration = recommended_duration
                        st.session_state.pomo_subj_sel = recommended_subject
                        st.session_state.pomo_topic_input = recommended_topic
                        st.session_state.pomo_elapsed = 0
                        st.session_state.pomo_start = datetime.now()
                        st.session_state.pomo_running = True
                        st.session_state.pomo_paused = False
                        st.rerun()
                else:
                    st.markdown(
                        '<div class="pomo-hint">Tip: plan a study block in Calendar &amp; Planner '
                        'to launch your next task from here.</div>',
                        unsafe_allow_html=True,
                    )
                pomo_subj = st.selectbox(
                    "Subject", SUBJECTS,
                    index=SUBJECTS.index(st.session_state.pomo_subject),
                    key="pomo_subj_sel", label_visibility="collapsed"
                )
                pomo_duration = st.select_slider(
                    "Session length",
                    options=FOCUS_DURATIONS,
                    value=st.session_state.pomo_duration,
                    format_func=lambda minutes: f"{minutes} min",
                    key="pomo_duration_sel",
                )
                pomo_topic = st.text_input(
                    "Focus task",
                    value=st.session_state.pomo_topic,
                    placeholder="e.g. TCP congestion control",
                    key="pomo_topic_input",
                    label_visibility="collapsed",
                )
                if st.session_state.pomo_paused:
                    st.markdown(
                        f'<div class="pomo-focus">Paused · <strong>{st.session_state.pomo_duration} min</strong> · '
                        f'{_html.escape(st.session_state.pomo_topic or "Untitled focus")}</div>',
                        unsafe_allow_html=True,
                    )
                start_label = "▶ Resume Focus" if st.session_state.pomo_paused else f"▶ Start {pomo_duration}-min Focus"
                if st.button(start_label, use_container_width=True):
                    st.session_state.pomo_running = True
                    st.session_state.pomo_start = datetime.now() - timedelta(seconds=st.session_state.pomo_elapsed)
                    st.session_state.pomo_subject = pomo_subj
                    st.session_state.pomo_topic = pomo_topic.strip()
                    st.session_state.pomo_duration = pomo_duration
                    st.session_state.pomo_paused = False
                    st.rerun()
                if st.session_state.pomo_paused and st.button("↺ Reset Session", use_container_width=True):
                    st.session_state.pomo_elapsed = 0
                    st.session_state.pomo_topic = ""
                    st.session_state.pomo_paused = False
                    st.rerun()
            else:
                duration_seconds = st.session_state.pomo_duration * 60
                elapsed = int((datetime.now() - st.session_state.pomo_start).total_seconds()) if st.session_state.pomo_start else 0
                remaining = max(0, duration_seconds - elapsed)
                mins, secs = divmod(remaining, 60)
                pct_done = min(1.0, elapsed / duration_seconds)
                st.markdown(f"""
                <div class="pomo-box active">
                  <div class="pomo-kicker">{'Time is up' if remaining == 0 else 'In focus'}</div>
                  <div class="pomo-count">{mins:02d}:{secs:02d}</div>
                  <div class="pomo-label">of {st.session_state.pomo_duration} min · {_html.escape(st.session_state.pomo_topic or 'Focus block')}</div>
                  <div class="pomo-focus"><strong>{_html.escape(st.session_state.pomo_topic or 'Open focus')}</strong><br>{_html.escape(st.session_state.pomo_subject)}</div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(pct_done)
                st.markdown(
                    '<div class="pomo-hint">One task only: silence notifications and keep the relevant notes open.</div>',
                    unsafe_allow_html=True,
                )
                col_pause, col_done, col_stop = st.columns(3)
                with col_pause:
                    if st.button("Ⅱ Pause", use_container_width=True, disabled=remaining == 0):
                        st.session_state.pomo_elapsed = elapsed
                        st.session_state.pomo_running = False
                        st.session_state.pomo_paused = True
                        st.rerun()
                with col_done:
                    if st.button("✅ Finish & save", use_container_width=True, disabled=elapsed < 60):
                        actual_minutes = min(st.session_state.pomo_duration, elapsed // 60)
                        log_pomodoro(
                            datetime.now().date(), "focus", actual_minutes,
                            st.session_state.pomo_subject, st.session_state.pomo_topic
                        )
                        st.session_state.pomo_running = False
                        st.session_state.pomo_start = None
                        st.session_state.pomo_elapsed = 0
                        st.session_state.pomo_paused = False
                        st.success(f"🍅 Saved {actual_minutes} focused minutes.")
                        st.rerun()
                with col_stop:
                    if st.button("✕ Discard", use_container_width=True):
                        st.session_state.pomo_running = False
                        st.session_state.pomo_start = None
                        st.session_state.pomo_elapsed = 0
                        st.session_state.pomo_topic = ""
                        st.session_state.pomo_paused = False
                        st.rerun()

        render_focus_session()



# Strip emoji prefix for clean page routing
page_clean = page.split(" ", 1)[1] if " " in page else page


def logs_to_df(logs):
    """Convert raw daily_logs rows to a clean DataFrame, safely handling the
    optional source_event_id column added by the DB migration."""
    _base_cols = ["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"]
    _extra = ["source_event_id"] if logs and len(logs[0]) > 9 else []
    df = pd.DataFrame(logs, columns=_base_cols + _extra)
    df["Date"] = pd.to_datetime(df["Date"])
    return df


def render_html_table(dataframe):
    """Render a DataFrame using the same compact HTML table style as Daily Entry."""
    if dataframe.empty:
        st.markdown(
            '<div style="color:#6e7681;text-align:center;padding:20px;">No data to display.</div>',
            unsafe_allow_html=True,
        )
        return

    table_df = dataframe.reset_index(drop=True)
    rows_html = []
    for _, row in table_df.iterrows():
        cells = []
        for column in table_df.columns:
            value = row[column]
            if pd.isna(value):
                display_value = "—"
            elif isinstance(value, (pd.Timestamp, datetime)):
                display_value = value.strftime("%b %d, %Y")
            elif isinstance(value, float):
                display_value = f"{value:.1f}"
            else:
                display_value = str(value)

            safe_value = _html.escape(display_value)
            style = "color:#c9d1d9;font-size:0.82rem;"
            title = ""

            if column == "Subject":
                subject_color = SUBJECT_COLORS.get(str(value), "#7c3aed")
                style = (f"background:{subject_color}22;color:{subject_color};border-radius:6px;"
                         "padding:2px 8px;font-size:0.73rem;font-weight:600;display:inline-block;")
                safe_value = f'<span style="{style}">{safe_value}</span>'
                style = ""
            elif column in {"Accuracy", "Status"}:
                numeric_value = None
                try:
                    numeric_value = float(str(value).rstrip("%"))
                except (TypeError, ValueError):
                    pass
                if numeric_value is not None:
                    color = "#22c55e" if numeric_value >= 75 else ("#f59e0b" if numeric_value >= 60 else "#ef4444")
                else:
                    color = (
                        "#22c55e" if any(label in display_value for label in ("Strong", "Complete", "🟢"))
                        else "#f59e0b" if any(label in display_value for label in ("Average", "Due soon", "Planned", "🟡"))
                        else "#ef4444"
                    )
                style = f"color:{color};font-weight:600;font-size:0.82rem;"
            elif column in {"ID", "Sessions", "PYQs", "Hours"}:
                style = "color:#f0f6fc;font-size:0.82rem;"

            if column == "Notes":
                style += "max-width:360px;white-space:normal;overflow-wrap:anywhere;line-height:1.4;"
            elif len(display_value) > 40:
                title = f' title="{_html.escape(display_value)}"'
                style += "max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"
            cells.append(f'<td style="{style}"{title}>{safe_value}</td>')
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    headers = "".join(f"<th>{_html.escape(str(column))}</th>" for column in table_df.columns)
    table_html = f"""
    <style>
    .html-data-table {{ width:100%;border-collapse:collapse;font-family:Inter,sans-serif; }}
    .html-data-table th {{ color:#6e7681;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;
                           padding:8px 10px;border-bottom:1px solid rgba(255,255,255,0.08);text-align:left; }}
    .html-data-table td {{ padding:8px 10px;border-bottom:1px solid rgba(255,255,255,0.04);vertical-align:middle; }}
    .html-data-table tr:hover td {{ background:rgba(255,255,255,0.03); }}
    </style>
    <div style="overflow-x:auto;border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:2px;">
      <table class="html-data-table">
        <thead><tr>{headers}</tr></thead>
        <tbody>{''.join(rows_html)}</tbody>
      </table>
    </div>"""
    st.html(textwrap.dedent(table_html))


def ics_escape(value):
    """Escape text for an iCalendar field."""
    return str(value).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def build_ics(events):
    """Build an all-day iCalendar download from normalized calendar events."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//GATE CSE Tracker//Calendar//EN", "CALSCALE:GREGORIAN"]
    for event in events:
        event_date = event["date"]
        next_date = event_date + timedelta(days=1)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{ics_escape(event['uid'])}@gate-cse-tracker",
            f"DTSTAMP:{datetime.now().strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART;VALUE=DATE:{event_date.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{next_date.strftime('%Y%m%d')}",
            f"SUMMARY:{ics_escape(event['title'])}",
            f"DESCRIPTION:{ics_escape(event.get('description', ''))}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


# ─────────────────────────────────────────────
#  PAGE: DASHBOARD
# ─────────────────────────────────────────────
if page_clean == "Dashboard":
    logs = get_all_daily_logs()
    focus_logs = get_all_pomodoro_sessions()
    today = datetime.now().date()
    quote = random.choice(MOTIVATIONAL_QUOTES)
    study_dates = [str(log[1]) for log in logs]
    study_dates.extend(str(session["date"]) for session in focus_logs)
    study_dates.extend(get_completed_planner_event_dates())
    streak = calculate_streak(study_dates, today=today)

    if logs:
        df = logs_to_df(logs)

        # Only use sessions where PYQs were actually attempted for accuracy metrics
        # Sessions with Attempted=0 have accuracy stored as 0 — not a real performance signal
        df_pyqs = df[df["Attempted"] > 0]

        total_hours = df["Hours"].sum()
        total_pyqs = int(df["Attempted"].sum())
        avg_accuracy = df_pyqs["Accuracy"].mean() if not df_pyqs.empty else 0.0

        today_df = df[df["Date"].dt.date == today]
        hours_today = today_df["Hours"].sum() if not today_df.empty else 0.0

        # ── Streak Banner ──
        streak_color = "#22c55e" if streak >= 7 else ("#f59e0b" if streak >= 3 else "#7c3aed")
        streak_emoji = "🔥" if streak >= 3 else ("✨" if streak >= 1 else "💤")
        streak_msg = ("🏆 Legendary! Keep it up!" if streak >= 30
                      else ("🌟 On fire!" if streak >= 7
                      else ("💪 Building momentum!" if streak >= 3
                      else ("🎯 Start your streak today!" if streak == 0 else "✅ Good start!"))))

        # Split into two cols — SVG must be its own st.markdown to render correctly
        banner_left, banner_right = st.columns([3, 1])
        with banner_left:
            st.markdown(f"""
            <div class="streak-banner">
              <div class="flame">{streak_emoji}</div>
              <div>
                <div style="display:flex;align-items:baseline;gap:10px;">
                  <div class="count" style="color:{streak_color};">{streak}</div>
                  <div style="color:#8b949e;font-size:1rem;font-family:Inter;">day streak</div>
                </div>
                <div class="label">{streak_msg}</div>
                <div class="quote">"{quote}"</div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        with banner_right:
            st.markdown(
                f'<div style="display:flex;justify-content:center;align-items:center;padding:12px 0;">'
                f'{daily_ring_html(hours_today)}'
                f'</div>',
                unsafe_allow_html=True
            )

        # ── KPI Row ──
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            st.metric("⏱️ Total Hours", f"{total_hours:.1f}h")
        with k2:
            week_start = today - timedelta(days=today.weekday())
            week_df = df[df["Date"].dt.date >= week_start]
            st.metric("📅 This Week", f"{week_df['Hours'].sum():.1f}h")
        with k3:
            st.metric("📚 PYQs Done", total_pyqs)
        with k4:
            st.metric("🎯 Avg Accuracy", f"{avg_accuracy:.1f}%")
        with k5:
            study_days = df["Date"].dt.date.nunique()
            st.metric("📆 Study Days", study_days)

        st.markdown("---")

        # ── Daily Action Plan ──
        st.markdown('<div class="section-title">🧭 Today\'s Action Plan</div>', unsafe_allow_html=True)
        action_col, compare_col = st.columns([1.2, 1])
        with action_col:
            deadline_rows = []
            for deadline in get_all_topic_deadlines():
                if deadline["completed"]:
                    continue
                try:
                    deadline_date = datetime.strptime(deadline["deadline"], "%Y-%m-%d").date()
                except (TypeError, ValueError):
                    continue
                days_left = (deadline_date - today).days
                if days_left <= 7:
                    deadline_rows.append((days_left, deadline["subject"], deadline_date))
            deadline_rows.sort(key=lambda item: (item[0], item[1]))

            today_events = get_planner_events_for_week(today, today)
            planned_today = sum(float(event["hours"]) for event in today_events)
            weak_subjects = []
            if not df_pyqs.empty:
                weak_subjects = list(
                    df_pyqs.groupby("Subject")["Accuracy"].mean().sort_values().loc[lambda values: values < 60].index
                )
            recommended_subject = (
                deadline_rows[0][1] if deadline_rows else
                (weak_subjects[0] if weak_subjects else (str(today_events[0]["subject"]) if today_events else SUBJECTS[0]))
            )
            plan_rows = [
                {"Priority": "🔴", "Action": f"Deadline: {subject}", "Due": "Today" if days == 0 else f"{days}d"}
                for days, subject, _ in deadline_rows[:3]
            ]
            if weak_subjects:
                plan_rows.append({"Priority": "🟠", "Action": f"Review weak subject: {weak_subjects[0]}", "Due": "Accuracy <60%"})
            if today_events:
                plan_rows.append({"Priority": "🔵", "Action": f"Complete {len(today_events)} planned session(s)", "Due": f"{planned_today:.1f}h planned"})
            if not plan_rows:
                plan_rows.append({"Priority": "🟢", "Action": "Start a focused study session", "Due": "Recommended"})
            render_html_table(pd.DataFrame(plan_rows))
            st.info(f"Recommended focus: **{recommended_subject}** · Start a {FOCUS_DURATIONS[1]}-minute session.")

        with compare_col:
            st.markdown('<div class="section-title">📊 Planned vs Actual</div>', unsafe_allow_html=True)
            week_start = today - timedelta(days=today.weekday())
            week_sunday = week_start + timedelta(days=6)
            week_events = get_planner_events_for_week(week_start, week_sunday)
            planned_week_hours = sum(float(event["hours"]) for event in week_events)
            actual_week_hours = float(df[(df["Date"].dt.date >= week_start) & (df["Date"].dt.date <= week_sunday)]["Hours"].sum())
            completion_pct = (actual_week_hours / planned_week_hours * 100) if planned_week_hours else 0
            pv1, pv2 = st.columns(2)
            pv1.metric("Planned", f"{planned_week_hours:.1f}h")
            pv2.metric("Actual", f"{actual_week_hours:.1f}h", delta=f"{actual_week_hours - planned_week_hours:+.1f}h")
            st.progress(min(1.0, completion_pct / 100) if planned_week_hours else 0)
            st.caption(f"Weekly completion: {completion_pct:.0f}% · {week_start.strftime('%b %d')}–{week_sunday.strftime('%b %d')}")

        # ── Heatmap + Radar ──
        hm_col, rad_col = st.columns([2.2, 1])
        with hm_col:
            st.markdown('<div class="section-title">📅 Study Activity — Last 90 Days</div>', unsafe_allow_html=True)
            st.markdown('<div style="color:#6e7681;font-size:0.75rem;margin-bottom:6px;">Darker = more hours</div>', unsafe_allow_html=True)
            hm_fig = create_heatmap_chart(df)
            st.plotly_chart(hm_fig, use_container_width=True, config={"displayModeBar": False})

        with rad_col:
            st.markdown('<div class="section-title">🕸️ Subject Accuracy</div>', unsafe_allow_html=True)
            if not df_pyqs.empty:
                subj_acc = df_pyqs.groupby("Subject")["Accuracy"].mean().to_dict()
                rad_fig = create_radar_chart(subj_acc)
                st.plotly_chart(rad_fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("Log some PYQ sessions to see the accuracy radar.")

        st.markdown("---")

        # ── Daily Goal Progress ──
        st.markdown('<div class="section-title">🎯 Daily Goal Progress</div>', unsafe_allow_html=True)
        goal_c1, goal_c2 = st.columns(2)
        with goal_c1:
            pct = min(100, (hours_today / DAILY_GOAL_HOURS) * 100)
            delta_val = f"+{hours_today:.1f}h today" if hours_today > 0 else "No sessions yet"
            st.metric("⏱️ Daily Study Goal", f"{hours_today:.1f}h / {DAILY_GOAL_HOURS:.0f}h", delta=delta_val)
            st.progress(pct / 100)
            if hours_today >= DAILY_GOAL_HOURS:
                st.success("🎉 Daily goal achieved!")
            elif hours_today > 0:
                remaining_h = DAILY_GOAL_HOURS - hours_today
                st.info(f"⚡ {remaining_h:.1f}h more to hit your daily goal")
            else:
                st.warning("No sessions logged today. Start now!")
        with goal_c2:
            acc_target = 75.0
            if not df_pyqs.empty:
                acc_pct = min(100, (avg_accuracy / acc_target) * 100)
                st.metric("🎯 Accuracy Goal", f"{avg_accuracy:.1f}% / {acc_target:.0f}%", delta=f"{acc_pct:.0f}%")
                st.progress(acc_pct / 100)
            else:
                st.metric("🎯 Accuracy Goal", "No PYQ data yet")
                st.info("Attempt PYQs in your sessions to track accuracy.")

        st.markdown("---")

        # ── Weekly Performance Chart ──
        st.markdown('<div class="section-title">📈 Weekly Hours Trend</div>', unsafe_allow_html=True)
        df_copy = df.copy()
        df_copy["Week"] = df_copy["Date"].dt.to_period("W").dt.start_time
        weekly = df_copy.groupby("Week")["Hours"].sum().reset_index()
        weekly.columns = ["Week", "Hours"]
        fig_weekly = px.bar(weekly, x="Week", y="Hours",
                             color_discrete_sequence=["#7c3aed"])
        fig_weekly.add_hline(y=DAILY_GOAL_HOURS * 7, line_dash="dot",
                              line_color="rgba(34,197,94,0.5)",
                              annotation_text=f"Weekly target {DAILY_GOAL_HOURS*7:.0f}h",
                              annotation_font_color="#22c55e")
        dark_layout(fig_weekly, height=280)
        st.plotly_chart(fig_weekly, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---")

        # ── Subject Leaderboard ──
        st.markdown('<div class="section-title">🏆 Subject Leaderboard</div>', unsafe_allow_html=True)
        # Accuracy only from sessions with PYQs; Hours from all sessions
        subj_hours = df.groupby("Subject")["Hours"].sum()
        subj_pyq_count = df.groupby("Subject")["Attempted"].sum()
        if not df_pyqs.empty:
            subj_acc_mean = df_pyqs.groupby("Subject")["Accuracy"].mean().round(1)
            subj_perf = pd.DataFrame({"Accuracy": subj_acc_mean, "Attempted": subj_pyq_count, "Hours": subj_hours}).fillna({"Accuracy": 0}).reset_index()
        else:
            subj_perf = pd.DataFrame({"Subject": df["Subject"].unique(), "Accuracy": 0, "Attempted": 0, "Hours": 0})
        subj_perf = subj_perf.sort_values("Accuracy", ascending=False).reset_index(drop=True)
        subj_perf["Rank"] = range(1, len(subj_perf) + 1)
        subj_perf["Status"] = subj_perf.apply(
            lambda r: "📚 Study only" if r["Attempted"] == 0 else ("🟢 Strong" if r["Accuracy"] >= 75 else ("🟡 Average" if r["Accuracy"] >= 60 else "🔴 Weak")),
            axis=1
        )
        render_html_table(subj_perf[["Rank", "Subject", "Accuracy", "Attempted", "Hours", "Status"]])

        # ── Today's Study Summary ──
        st.markdown("---")
        st.markdown('<div class="section-title">📝 Today\'s Study Summary</div>', unsafe_allow_html=True)
        today_sessions = len(today_df)
        today_pyqs = int(today_df["Attempted"].sum()) if not today_df.empty else 0
        focus_count = get_pomodoro_today()
        sum_c1, sum_c2, sum_c3, sum_c4 = st.columns(4)
        sum_c1.metric("Sessions Logged", today_sessions)
        sum_c2.metric("Study Time", f"{hours_today:.1f}h")
        sum_c3.metric("PYQs Attempted", today_pyqs)
        sum_c4.metric("Focus Sessions", focus_count)

        if not today_df.empty:
            today_summary = today_df.groupby("Subject", as_index=False).agg(
                Sessions=("ID", "count"), Hours=("Hours", "sum"),
                PYQs=("Attempted", "sum"), Accuracy=("Accuracy", "mean")
            ).sort_values("Hours", ascending=False)
            today_summary["Hours"] = today_summary["Hours"].round(1)
            today_summary["Accuracy"] = today_summary["Accuracy"].round(1)
            render_html_table(today_summary[["Subject", "Sessions", "Hours", "PYQs", "Accuracy"]])
        else:
            st.info("No study sessions logged today yet. Start from Daily Entry or Focus Session.")

        # ── Focus Session History ──
        focus_logs = get_all_pomodoro_sessions()
        if focus_logs:
            st.markdown("---")
            st.markdown('<div class="section-title">🍅 Focus Session History</div>', unsafe_allow_html=True)
            focus_df = pd.DataFrame(
                focus_logs,
                columns=["ID", "Date", "Type", "Duration", "Subject", "Topic", "Completed"]
            )
            focus_df["Date"] = pd.to_datetime(focus_df["Date"])
            focus_display = focus_df.rename(columns={
                "Duration": "Minutes", "Topic": "Focus Task"
            })[["ID", "Date", "Subject", "Focus Task", "Minutes"]]
            render_html_table(focus_display)

            edit_focus_col, delete_focus_col = st.columns(2)
            focus_ids = focus_df["ID"].astype(int).tolist()
            with edit_focus_col:
                with st.expander("✏️ Edit Focus Session"):
                    edit_focus_id = st.selectbox("Select focus session", focus_ids, key="edit_focus_id")
                    selected_focus = focus_df[focus_df["ID"] == edit_focus_id].iloc[0]
                    edit_focus_date = st.date_input(
                        "Date", value=selected_focus["Date"].date(), key=f"edit_focus_date_{edit_focus_id}"
                    )
                    edit_focus_subject = st.selectbox(
                        "Subject", SUBJECTS,
                        index=SUBJECTS.index(selected_focus["Subject"]) if selected_focus["Subject"] in SUBJECTS else 0,
                        key=f"edit_focus_subject_{edit_focus_id}"
                    )
                    edit_focus_duration = st.selectbox(
                        "Duration", FOCUS_DURATIONS,
                        index=FOCUS_DURATIONS.index(int(selected_focus["Duration"]))
                        if int(selected_focus["Duration"]) in FOCUS_DURATIONS else 0,
                        format_func=lambda minutes: f"{minutes} minutes",
                        key=f"edit_focus_duration_{edit_focus_id}"
                    )
                    edit_focus_topic = st.text_input(
                        "Focus task", value=str(selected_focus["Topic"] or ""), key=f"edit_focus_topic_{edit_focus_id}"
                    )
                    if st.button("💾 Save Focus Session", type="primary", use_container_width=True):
                        update_pomodoro_session(
                            edit_focus_id, edit_focus_date, edit_focus_duration,
                            edit_focus_subject, edit_focus_topic
                        )
                        st.success("Focus session updated.")
                        st.rerun()
            with delete_focus_col:
                with st.expander("🗑️ Delete Focus Session"):
                    delete_focus_id = st.selectbox("Select focus session", focus_ids, key="delete_focus_id")
                    if st.button("🗑️ Delete Focus Session", use_container_width=True):
                        delete_pomodoro_session(delete_focus_id)
                        st.success("Focus session deleted.")
                        st.rerun()

        # ── Today's Planned Sessions ──
        events = get_planner_events_for_week(today, today)
        if events:
            st.markdown("---")
            st.markdown('<div class="section-title">📌 Today\'s Planned Sessions</div>', unsafe_allow_html=True)
            ev_df = pd.DataFrame(events, columns=["ID", "Date", "Subject", "Topic", "Hours", "Priority", "Note", "Completed"])
            done_count = int(ev_df["Completed"].sum())
            total_count = len(ev_df)
            p_hours = ev_df["Hours"].sum()
            st.progress(done_count / total_count if total_count > 0 else 0)
            st.caption(f"{done_count}/{total_count} sessions completed · {p_hours:.1f}h planned")
            for _, ev in ev_df.iterrows():
                p_map = {1: ("p-high", "High"), 2: ("p-medium", "Medium"), 3: ("p-low", "Low")}
                p_cls, p_lbl = p_map.get(int(ev["Priority"]), ("p-low", "Low"))
                done_style = "opacity:0.5;text-decoration:line-through;" if ev["Completed"] else ""
                st.markdown(f"""
                <div class="kanban-card" style="margin-bottom:4px;{done_style}">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                      <div class="card-topic">{ev['Topic'] or ev['Subject']}</div>
                      <div class="card-meta">
                        <span class="priority-chip {p_cls}">{p_lbl}</span>
                        <span>📚 {ev['Subject']}</span>
                        <span>⏱️ {ev['Hours']:.1f}h</span>
                      </div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

    else:
        st.title("🎯 GATE CSE Tracker")
        st.markdown(f'<div style="color:#8b949e;font-style:italic;font-size:0.9rem;margin-bottom:2rem;">"{quote}"</div>', unsafe_allow_html=True)
        if focus_logs:
            streak_color = "#22c55e" if streak >= 7 else ("#f59e0b" if streak >= 3 else "#7c3aed")
            st.markdown(
                f'<div class="streak-banner"><div class="flame">{"🔥" if streak >= 3 else "✨"}</div>'
                f'<div><div style="display:flex;align-items:baseline;gap:10px;">'
                f'<div class="count" style="color:{streak_color};">{streak}</div>'
                f'<div style="color:#8b949e;font-size:1rem;">day streak</div></div>'
                f'<div class="label">Completed focus sessions count toward your streak</div></div></div>',
                unsafe_allow_html=True,
            )
            focus_today_minutes = sum(
                int(session["duration_minutes"])
                for session in focus_logs
                if str(session["date"])[:10] == str(today)
            )
            st.metric("🍅 Focus time today", f"{focus_today_minutes // 60}h {focus_today_minutes % 60}m")
            st.info("Add Daily Entry logs to track PYQs, study hours, and subject-level progress.")
        else:
            st.info("👋 Welcome! Add your first study session from **Daily Entry** to get started.")
            st.markdown("""
            **Quick start:**
            1. Go to **📝 Daily Entry** → log today's study session
            2. Come back to **🏠 Dashboard** to see your progress
            3. Use **🗓️ Planner Calendar** to plan your week
            """)


# ─────────────────────────────────────────────
#  PAGE: DAILY ENTRY
# ─────────────────────────────────────────────
elif page_clean in ("Daily Entry", "Daily Entry & Deadlines"):
    st.title("📝 Daily Study Log")
    st.caption("Capture the work while it's fresh. Edit anything later from the table below.")

    logs = get_all_daily_logs()
    today = datetime.now().date()

    today_logs = pd.DataFrame()
    if logs:
        # Build df with robust column list — handle extra source_event_id column gracefully
        _raw_cols = ["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"]
        _extra = ["source_event_id"] if len(logs[0]) > 9 else []
        df_all = pd.DataFrame(logs, columns=_raw_cols + _extra)
        df_all["Date"] = pd.to_datetime(df_all["Date"])
        today_logs = df_all[df_all["Date"].dt.date == today]

    # ── Date header ──
    today_full = today.strftime("%A, %B %d, %Y").replace(" 0", " ")
    st.markdown(
        f'<div style="color:#8b949e;font-size:0.82rem;margin-bottom:1rem;">'
        f'📅 <strong style="color:#c9d1d9;">{today_full}</strong>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Today's Progress Summary ──
    st.markdown('<div class="section-title">📊 Today\'s Progress</div>', unsafe_allow_html=True)
    if not today_logs.empty:
        t1, t2, t3, t4 = st.columns(4)
        t1.metric("Sessions Today", len(today_logs))
        t2.metric("Hours Today", f"{today_logs['Hours'].sum():.1f}h")
        t3.metric("PYQs Today", int(today_logs['Attempted'].sum()))
        pyq_today = today_logs[today_logs['Attempted'] > 0]
        t4.metric("Accuracy Today", f"{pyq_today['Accuracy'].mean():.1f}%" if not pyq_today.empty else "—")

        hours_today = today_logs["Hours"].sum()
        goal_pct = min(1.0, hours_today / DAILY_GOAL_HOURS)
        st.progress(goal_pct)
        remaining = max(0, DAILY_GOAL_HOURS - hours_today)
        if goal_pct >= 1.0:
            st.success("🎉 Daily 8h goal achieved! Excellent work!")
        else:
            st.info(f"⚡ {remaining:.1f}h remaining to hit your daily 8h goal")
    else:
        st.warning("⏳ No sessions recorded yet today. Add your first session below!")

    # ── Today's Planned Sessions Panel ──
    today_events = get_planner_events_for_week(today, today)
    if today_events:
        st.markdown("---")
        st.markdown('<div class="section-title">📌 Today\'s Planned Sessions — Mark &amp; Log</div>', unsafe_allow_html=True)
        st.caption("Mark a session done here to automatically add it to your Daily Log and heatmap.")
        tev_df = pd.DataFrame(today_events, columns=["ID", "Date", "Subject", "Topic", "Hours", "Priority", "Note", "Completed"])
        for _, tev in tev_df.iterrows():
            ev_id = int(tev["ID"])
            existing_log = get_log_by_event_id(ev_id)
            already_logged = existing_log is not None
            is_done = bool(tev["Completed"])

            p_map = {1: ("🔴", "#ef4444"), 2: ("🟡", "#f59e0b"), 3: ("🟢", "#22c55e")}
            p_emoji, p_color = p_map.get(int(tev["Priority"]), ("🟢", "#22c55e"))
            done_badge = ' <span style="background:#22c55e22;color:#22c55e;border-radius:6px;padding:1px 8px;font-size:0.7rem;font-weight:600;">&#10003; DONE</span>' if is_done else ""
            logged_badge = ' <span style="background:#7c3aed22;color:#a78bfa;border-radius:6px;padding:1px 8px;font-size:0.7rem;font-weight:600;">&#x1F4DD; LOGGED</span>' if already_logged else ""

            with st.container(border=True):
                pc1, pc2 = st.columns([5, 2])
                with pc1:
                    st.markdown(
                        f'<div style="display:flex;align-items:center;gap:8px;">'
                        f'<span style="font-size:0.85rem;font-weight:600;color:#f0f6fc;">'
                        f'{_html.escape(str(tev["Topic"]))}</span>'
                        f'<span style="color:#8b949e;font-size:0.78rem;">&#183; {_html.escape(str(tev["Subject"]))} &#183; &#9200; {tev["Hours"]:.1f}h</span>'
                        f'{done_badge}{logged_badge}</div>',
                        unsafe_allow_html=True
                    )
                with pc2:
                    if not already_logged:
                        if st.button("✅ Mark Done & Log", key=f"tev_log_{ev_id}", use_container_width=True, type="primary"):
                            set_planner_event_completion(ev_id, True)
                            add_daily_log_from_event(
                                ev_id, today,
                                str(tev["Subject"]), str(tev["Topic"]),
                                float(tev["Hours"])
                            )
                            st.success(f"✅ '{tev['Topic']}' marked done and logged!")
                            st.rerun()
                    else:
                        if st.button("↩ Undo Log", key=f"tev_undo_{ev_id}", use_container_width=True):
                            set_planner_event_completion(ev_id, False)
                            delete_log_by_event_id(ev_id)
                            st.rerun()

    st.markdown("---")

    # ── Quick Templates ──
    st.markdown('<div class="section-title">⚡ Quick Entry</div>', unsafe_allow_html=True)
    templates = {
        "OS Quick": {"subject": "OS", "topic": "Processes", "hours": 2.0, "pyqs": 10},
        "DBMS Quick": {"subject": "DBMS", "topic": "SQL Queries", "hours": 2.0, "pyqs": 10},
        "Algo Quick": {"subject": "Algo", "topic": "Dynamic Programming", "hours": 2.0, "pyqs": 10},
        "CN Quick": {"subject": "CN", "topic": "TCP/IP", "hours": 2.0, "pyqs": 10},
        "Maths Quick": {"subject": "Maths", "topic": "Probability", "hours": 2.0, "pyqs": 10},
    }
    template_mode = st.radio("Template", ["Custom"] + list(templates.keys()), horizontal=True)

    col1, col2 = st.columns(2)
    with col1:
        entry_date = st.date_input("Date", today)
        if template_mode != "Custom":
            tmpl = templates[template_mode]
            subject = st.selectbox("Subject", SUBJECTS, index=SUBJECTS.index(tmpl["subject"]))
            topic = st.text_input("Topic", value=tmpl["topic"])
            hours = st.number_input("Hours Studied", min_value=0.0, step=0.5, value=tmpl["hours"])
        else:
            subject = st.selectbox("Subject", SUBJECTS)
            topic = st.text_input("Topic", placeholder="e.g., Deadlock, Hashing, DP, etc.")
            hours = st.number_input("Hours Studied", min_value=0.0, step=0.5, value=2.0)

    with col2:
        if template_mode != "Custom":
            pyqs_attempted = st.number_input("PYQs Attempted", min_value=0, step=1, value=templates[template_mode]["pyqs"])
        else:
            pyqs_attempted = st.number_input("PYQs Attempted", min_value=0, step=1, value=0)
        pyqs_correct = st.number_input("PYQs Correct", min_value=0, step=1, value=0)
        difficulty = st.selectbox("Difficulty", DIFFICULTY)

    if pyqs_attempted > 0:
        calc_acc = (pyqs_correct / pyqs_attempted) * 100
        color = "#22c55e" if calc_acc >= 75 else ("#f59e0b" if calc_acc >= 60 else "#ef4444")
        st.markdown(f'<div style="padding:10px 16px;background:var(--surface,#161b22);border-radius:8px;border-left:3px solid {color};margin:8px 0;">📊 Accuracy: <strong style="color:{color};">{calc_acc:.1f}%</strong></div>', unsafe_allow_html=True)

    if st.button("💾 Save Study Session", type="primary", use_container_width=True):
        if topic.strip() and int(pyqs_correct) <= int(pyqs_attempted):
            add_daily_log(str(entry_date), subject, topic.strip(), hours, int(pyqs_attempted), int(pyqs_correct), difficulty)
            st.success("✅ Entry saved successfully!")
            st.balloons()
            st.rerun()
        else:
            st.error("❌ Please add a topic and ensure correct ≤ attempted.")

    st.markdown("---")

    # ── All Sessions Log Table + Edit/Delete ──
    st.markdown('<div class="section-title">📋 All Study Sessions</div>', unsafe_allow_html=True)
    logs2 = get_all_daily_logs()
    if logs2:
        _raw_cols2 = ["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"]
        _extra2 = ["source_event_id"] if len(logs2[0]) > 9 else []
        df2 = pd.DataFrame(logs2, columns=_raw_cols2 + _extra2)
        df2["Date"] = pd.to_datetime(df2["Date"])

        # ── Date filter ──
        fcol1, fcol2, fcol3 = st.columns([1.5, 1.5, 1])
        with fcol1:
            min_d = df2["Date"].min().date()
            max_d = df2["Date"].max().date()
            filter_date = st.date_input(
                "📅 Filter by date range",
                value=(min_d, max_d),
                min_value=min_d, max_value=max_d,
                key="log_date_filter"
            )
        with fcol2:
            filter_subj = st.multiselect("Subject filter", SUBJECTS, default=[], key="log_subj_filter")
        with fcol3:
            st.markdown("<br>", unsafe_allow_html=True)
            export_filtered = st.checkbox("Show only filtered", value=False, key="log_filter_active")

        # Apply filters
        df_view = df2.copy()
        if isinstance(filter_date, (list, tuple)) and len(filter_date) == 2:
            df_view = df_view[(df_view["Date"].dt.date >= filter_date[0]) & (df_view["Date"].dt.date <= filter_date[1])]
        if filter_subj:
            df_view = df_view[df_view["Subject"].isin(filter_subj)]

        st.caption(f"Showing {len(df_view)} of {len(df2)} entries")

        # ── HTML Table (always renders, no black box) ──
        diff_colors = {"Easy": "#22c55e", "Medium": "#f59e0b", "Hard": "#ef4444"}
        subj_pill_map = {s: CHART_COLORS[i % len(CHART_COLORS)] for i, s in enumerate(SUBJECTS)}

        rows_html = ""
        for _, r in df_view.iterrows():
            acc = float(r["Accuracy"])
            acc_color = "#22c55e" if acc >= 75 else ("#f59e0b" if acc >= 60 else ("#ef4444" if float(r["Attempted"]) > 0 else "#6e7681"))
            acc_text = f"{acc:.0f}%" if float(r["Attempted"]) > 0 else "—"
            diff_color = diff_colors.get(str(r["Difficulty"]), "#6e7681")
            date_str = r["Date"].strftime("%b %d, %Y")
            topic_safe = _html.escape(str(r["Topic"]))
            subj_safe = _html.escape(str(r["Subject"]))
            rows_html += f"""
            <tr>
              <td style="color:#6e7681;font-size:0.75rem;width:32px;">#{int(r['ID'])}</td>
              <td style="color:#8b949e;font-size:0.8rem;white-space:nowrap;">{date_str}</td>
              <td><span style="background:{subj_pill_map.get(r['Subject'],'#7c3aed')}22;color:{subj_pill_map.get(r['Subject'],'#7c3aed')};border-radius:6px;padding:2px 8px;font-size:0.73rem;font-weight:600;">{subj_safe}</span></td>
              <td style="color:#c9d1d9;font-size:0.82rem;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="{topic_safe}">{topic_safe}</td>
              <td style="color:#f0f6fc;font-size:0.82rem;text-align:center;">{float(r['Hours']):.1f}h</td>
              <td style="color:#8b949e;font-size:0.78rem;text-align:center;">{int(r['Attempted'])}/{int(r['Correct'])}</td>
              <td style="color:{acc_color};font-weight:600;font-size:0.82rem;text-align:center;">{acc_text}</td>
              <td><span style="color:{diff_color};font-size:0.73rem;font-weight:600;">{_html.escape(str(r['Difficulty']))}</span></td>
            </tr>"""

        table_html = f"""
        <style>
        .log-table {{ width:100%;border-collapse:collapse;font-family:Inter,sans-serif; }}
        .log-table th {{ color:#6e7681;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;
                         padding:8px 10px;border-bottom:1px solid rgba(255,255,255,0.08);text-align:left; }}
        .log-table td {{ padding:8px 10px;border-bottom:1px solid rgba(255,255,255,0.04);vertical-align:middle; }}
        .log-table tr:hover td {{ background:rgba(255,255,255,0.03); }}
        </style>
        <div style="overflow-x:auto;border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:2px;">
        <table class="log-table">
          <thead><tr>
            <th>#</th><th>Date</th><th>Subject</th><th>Topic</th>
            <th>Hours</th><th>PYQs</th><th>Acc%</th><th>Diff</th>
          </tr></thead>
          <tbody>{rows_html if rows_html else '<tr><td colspan="8" style="text-align:center;color:#6e7681;padding:20px;">No entries match the filter.</td></tr>'}</tbody>
        </table>
        </div>"""
        st.markdown(table_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Export button
        export_df = df_view[["ID","Date","Subject","Topic","Hours","Attempted","Correct","Accuracy","Difficulty"]].copy()
        export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
        st.download_button("📥 Export CSV", export_df.to_csv(index=False), "study_logs.csv", "text/csv")

        st.markdown("---")

        # ── Edit & Delete side by side ──
        edit_col, del_col = st.columns(2)

        # Build filtered ID list for both pickers (shows only currently visible entries)
        filtered_ids = list(df_view["ID"].astype(int))
        if not filtered_ids:
            filtered_ids = list(df2["ID"].astype(int))
        id_label_fn = lambda x, df=df2: (
            lambda r: f"#{int(r['ID'])} · {r['Date'].strftime('%b %d')} · {r['Subject']} · {str(r['Topic'])[:22]}"
        )(df[df["ID"] == x].iloc[0]) if len(df[df["ID"] == x]) > 0 else str(x)

        # ── Edit Entry ──
        with edit_col:
            with st.expander("✏️ Edit an Entry", expanded=False):
                edit_choice = st.selectbox(
                    "Select entry to edit",
                    options=filtered_ids,
                    format_func=lambda x: id_label_fn(x),
                    key="edit_log_select"
                )
                sel = df2[df2["ID"] == edit_choice].iloc[0]

                ec1, ec2 = st.columns(2)
                with ec1:
                    e_date  = st.date_input("Date", value=sel["Date"].date(), key=f"ed_{edit_choice}_date")
                    e_subj  = st.selectbox("Subject", SUBJECTS,
                                           index=SUBJECTS.index(sel["Subject"]) if sel["Subject"] in SUBJECTS else 0,
                                           key=f"ed_{edit_choice}_subj")
                    e_diff  = st.selectbox("Difficulty", DIFFICULTY,
                                           index=DIFFICULTY.index(sel["Difficulty"]) if sel["Difficulty"] in DIFFICULTY else 0,
                                           key=f"ed_{edit_choice}_diff")
                with ec2:
                    e_hours = st.number_input("Hours", min_value=0.0, max_value=24.0, step=0.5,
                                              value=float(sel["Hours"]), key=f"ed_{edit_choice}_hrs")
                    e_att   = st.number_input("PYQs Attempted", min_value=0, step=1,
                                              value=int(sel["Attempted"]), key=f"ed_{edit_choice}_att")
                    e_cor   = st.number_input("PYQs Correct", min_value=0, step=1,
                                              value=int(sel["Correct"]), key=f"ed_{edit_choice}_cor")
                e_topic = st.text_input("Topic", value=str(sel["Topic"]), key=f"ed_{edit_choice}_topic")

                if e_att > 0:
                    _ap = (e_cor / e_att) * 100
                    _ac = "#22c55e" if _ap >= 75 else ("#f59e0b" if _ap >= 60 else "#ef4444")
                    st.markdown(f'<div style="padding:5px 10px;border-radius:6px;border-left:3px solid {_ac};background:{_ac}11;font-size:0.8rem;">Accuracy: <strong style="color:{_ac};">{_ap:.1f}%</strong></div>', unsafe_allow_html=True)

                if st.button("💾 Save Changes", type="primary", use_container_width=True, key="btn_save_edit"):
                    if not e_topic.strip():
                        st.error("Topic cannot be empty.")
                    elif e_cor > e_att:
                        st.error("Correct cannot exceed Attempted.")
                    else:
                        update_daily_log(edit_choice, str(e_date), e_subj, e_topic.strip(),
                                         e_hours, e_att, e_cor, e_diff)
                        st.success(f"✅ Entry #{edit_choice} updated!")
                        st.rerun()

        # ── Delete Entry ──
        with del_col:
            with st.expander("🗑️ Delete an Entry", expanded=False):
                del_choice = st.selectbox(
                    "Select entry to delete",
                    options=filtered_ids,
                    format_func=lambda x: id_label_fn(x),
                    key="del_log_select"
                )
                del_row = df2[df2["ID"] == del_choice].iloc[0]
                st.markdown(f"""
                <div style="background:#ef444411;border:1px solid #ef44442a;border-radius:8px;padding:10px 14px;margin:8px 0;">
                  <div style="color:#ef4444;font-weight:600;font-size:0.82rem;">⚠️ Entry #{int(del_row['ID'])}</div>
                  <div style="color:#c9d1d9;font-size:0.8rem;margin-top:4px;">{del_row['Date'].strftime('%b %d, %Y')} · {_html.escape(str(del_row['Subject']))} · {_html.escape(str(del_row['Topic'])[:30])}</div>
                  <div style="color:#8b949e;font-size:0.75rem;margin-top:2px;">{float(del_row['Hours']):.1f}h · This action cannot be undone.</div>
                </div>""", unsafe_allow_html=True)
                if st.button("🗑️ Confirm Delete", type="secondary", use_container_width=True, key="btn_confirm_del"):
                    delete_log(del_choice)
                    st.success(f"✅ Deleted entry #{del_choice}.")
                    st.rerun()
    else:
        st.info("No entries yet. Log your first session above!")

    # ── Deadlines companion ──
    st.markdown("---")
    st.markdown('<div class="section-title">⏳ Subject Deadlines</div>', unsafe_allow_html=True)
    deadline_rows = get_all_topic_deadlines()
    subject_deadlines = {row["subject"]: row for row in deadline_rows}
    deadline_subject = st.selectbox("Subject", DEADLINE_SUBJECTS, key="daily_deadline_subject")
    current_deadline = subject_deadlines.get(deadline_subject)
    deadline_from_default = datetime.now().date()
    deadline_default = deadline_from_default + timedelta(days=14)
    if current_deadline:
        try:
            deadline_from_default = datetime.strptime(
                str(current_deadline["start_date"] or datetime.now().date()), "%Y-%m-%d"
            ).date()
        except (KeyError, TypeError, ValueError):
            deadline_from_default = datetime.now().date()
        deadline_default = datetime.strptime(current_deadline["deadline"], "%Y-%m-%d").date()
    with st.form("daily_deadline_form"):
        deadline_from_date = st.date_input("From date", deadline_from_default)
        deadline_date = st.date_input("To date", deadline_default)
        deadline_note = st.text_input("Plan note", value=str(current_deadline["notes"] or "") if current_deadline else "")
        deadline_done = st.checkbox("Completed", value=bool(current_deadline["completed"]) if current_deadline else False)
        save_deadline = st.form_submit_button("💾 Save subject deadline", type="primary")
    if save_deadline:
        if deadline_date < deadline_from_date:
            st.error("To date must be on or after the From date.")
        else:
            upsert_topic_deadline(
                deadline_subject, "", deadline_date, deadline_note, deadline_done,
                start_date=deadline_from_date
            )
            st.success(f"Deadline saved for {deadline_subject}.")
            st.rerun()
    if current_deadline and st.button("🗑️ Delete subject deadline", key="daily_delete_deadline"):
        delete_topic_deadline(current_deadline["id"])
        st.rerun()

    st.markdown('<div class="section-title">📋 Deadline Overview</div>', unsafe_allow_html=True)
    deadline_logs = get_all_daily_logs()
    deadline_progress = {}
    if deadline_logs:
        deadline_df = logs_to_df(deadline_logs)
        progress_df = deadline_df.groupby("Subject", as_index=False).agg(
            Hours=("Hours", "sum"), Sessions=("ID", "count")
        )
        deadline_progress = {row["Subject"]: row for _, row in progress_df.iterrows()}

    deadline_overview = []
    today = datetime.now().date()
    deadline_subjects = list(dict.fromkeys(
        DEADLINE_SUBJECTS + [subject for subject in subject_deadlines if subject != "Maths"]
    ))
    for subject in deadline_subjects:
        saved = subject_deadlines.get(subject)
        progress = deadline_progress.get(subject)
        if saved:
            target = datetime.strptime(saved["deadline"], "%Y-%m-%d").date()
            try:
                start = datetime.strptime(
                    str(saved["start_date"] or today), "%Y-%m-%d"
                ).date()
            except (KeyError, TypeError, ValueError):
                start = today
            days_left = (target - today).days
            status = "Complete" if saved["completed"] else (
                "Overdue" if days_left < 0 else ("Due soon" if days_left <= 7 else "Planned")
            )
            start_label = start.strftime("%b %d, %Y")
            target_label = target.strftime("%b %d, %Y")
        else:
            days_left, status, start_label, target_label = None, "No deadline", "—", "—"
        deadline_overview.append({
            "Subject": subject, "From": start_label, "To": target_label, "Days Left": days_left,
            "Status": status, "Hours": round(float(progress["Hours"]) if progress is not None else 0.0, 1),
            "Sessions": int(progress["Sessions"]) if progress is not None else 0,
        })

    deadline_overview_df = pd.DataFrame(deadline_overview)
    deadline_statuses = ["Overdue", "Due soon", "Planned", "No deadline", "Complete"]
    deadline_filter = st.multiselect(
        "Show deadline statuses", deadline_statuses, default=deadline_statuses, key="daily_deadline_status_filter"
    )
    deadline_overview_df = deadline_overview_df[deadline_overview_df["Status"].isin(deadline_filter)]
    render_html_table(deadline_overview_df)

    if subject_deadlines:
        st.markdown('<div class="section-title">⚙️ Manage saved deadlines</div>', unsafe_allow_html=True)
        saved_subjects = sorted(subject_deadlines)
        manage_subject = st.selectbox(
            "Select a saved subject deadline",
            saved_subjects,
            key="manage_deadline_subject",
        )
        manage_deadline = subject_deadlines[manage_subject]
        manage_from_default = datetime.now().date()
        try:
            manage_from_default = datetime.strptime(
                str(manage_deadline["start_date"] or manage_from_default), "%Y-%m-%d"
            ).date()
        except (KeyError, TypeError, ValueError):
            pass
        manage_to_default = datetime.strptime(manage_deadline["deadline"], "%Y-%m-%d").date()

        manage_edit_col, manage_delete_col = st.columns([2, 1])
        with manage_edit_col:
            with st.expander("✏️ Edit selected deadline", expanded=False):
                with st.form("manage_deadline_edit_form"):
                    manage_from = st.date_input("From date", manage_from_default, key="manage_deadline_from")
                    manage_to = st.date_input("To date", manage_to_default, key="manage_deadline_to")
                    manage_notes = st.text_input(
                        "Plan note", value=str(manage_deadline["notes"] or ""), key="manage_deadline_notes"
                    )
                    manage_complete = st.checkbox(
                        "Completed", value=bool(manage_deadline["completed"]), key="manage_deadline_complete"
                    )
                    save_managed_deadline = st.form_submit_button("💾 Save changes", type="primary")
                if save_managed_deadline:
                    if manage_to < manage_from:
                        st.error("To date must be on or after the From date.")
                    else:
                        upsert_topic_deadline(
                            manage_subject, "", manage_to, manage_notes, manage_complete,
                            start_date=manage_from
                        )
                        st.success("Deadline updated.")
                        st.rerun()
        with manage_delete_col:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            st.caption(f"{manage_subject}: {manage_from_default:%b %d} → {manage_to_default:%b %d, %Y}")
            if st.button("🗑️ Delete selected", key="manage_delete_deadline", use_container_width=True):
                delete_topic_deadline(manage_deadline["id"])
                st.success("Deadline deleted.")
                st.rerun()





# ─────────────────────────────────────────────
#  PAGE: STUDY INSIGHTS
# ─────────────────────────────────────────────
elif page_clean in ("Study Insights", "Study Insights & Subjects"):
    st.title("📈 Study Insights")
    st.caption("Your study, made visible. See which subjects are getting your time, and where consistency is building.")

    logs = get_all_daily_logs()
    if not logs:
        st.info("No study sessions yet. Add your first entry from Daily Entry.")

    else:
        df = logs_to_df(logs)
        df["Topic"] = df["Topic"].str.strip()

        fcol1, fcol2, fcol3 = st.columns([1.3, 1.3, 1])
        with fcol1:
            date_range = st.date_input("Date range", value=(df["Date"].min().date(), datetime.now().date()))
        with fcol2:
            sel_subjects = st.multiselect("Subjects", SUBJECTS, default=[])
        with fcol3:
            granularity = st.selectbox("Trend view", ["Daily", "Weekly"])

        filtered = df.copy()
        if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
            filtered = filtered[(filtered["Date"].dt.date >= date_range[0]) & (filtered["Date"].dt.date <= date_range[1])]
        if sel_subjects:
            filtered = filtered[filtered["Subject"].isin(sel_subjects)]

        if filtered.empty:
            st.warning("No sessions match these filters.")
        else:
            total_hours = filtered["Hours"].sum()
            study_days = filtered["Date"].dt.date.nunique()
            topic_count = filtered["Topic"].nunique()
            avg_per_day = total_hours / study_days if study_days else 0

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Study Hours", f"{total_hours:.1f}h")
            m2.metric("Active Days", study_days)
            m3.metric("Topics Covered", topic_count)
            m4.metric("Avg Hours/Day", f"{avg_per_day:.1f}h")

            st.markdown("---")

            # Time invested
            c1, c2 = st.columns([1.4, 1])
            with c1:
                st.markdown('<div class="section-title">⏱️ Time Invested</div>', unsafe_allow_html=True)
                trend = filtered.copy()
                if granularity == "Weekly":
                    trend["Period"] = trend["Date"].dt.to_period("W").dt.start_time
                    trend = trend.groupby("Period", as_index=False).agg(Hours=("Hours", "sum"))
                    x_ax = "Period"
                else:
                    trend = trend.groupby("Date", as_index=False).agg(Hours=("Hours", "sum"))
                    x_ax = "Date"
                fig = px.bar(trend, x=x_ax, y="Hours", color_discrete_sequence=["#7c3aed"])
                fig.add_hline(y=DAILY_GOAL_HOURS if granularity == "Daily" else DAILY_GOAL_HOURS * 7,
                               line_dash="dot", line_color="rgba(34,197,94,0.5)",
                               annotation_text="Target", annotation_font_color="#22c55e")
                dark_layout(fig, height=320)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            with c2:
                st.markdown('<div class="section-title">📚 Time by Subject</div>', unsafe_allow_html=True)
                subj_h = filtered.groupby("Subject", as_index=False)["Hours"].sum().sort_values("Hours")
                fig2 = px.bar(subj_h, x="Hours", y="Subject", orientation="h",
                               color="Subject", color_discrete_sequence=CHART_COLORS)
                dark_layout(fig2, height=320, show_legend=False)
                st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

            st.markdown("---")

            # Accuracy trend + Study rhythm
            c3, c4 = st.columns(2)
            with c3:
                st.markdown('<div class="section-title">🎯 Accuracy Trend</div>', unsafe_allow_html=True)
                acc_trend = filtered.groupby("Date", as_index=False)["Accuracy"].mean()
                fig3 = px.line(acc_trend, x="Date", y="Accuracy", markers=True,
                                color_discrete_sequence=["#06b6d4"])
                fig3.add_hline(y=75, line_dash="dot", line_color="rgba(34,197,94,0.5)",
                                annotation_text="75% target", annotation_font_color="#22c55e")
                dark_layout(fig3, height=280)
                fig3.update_traces(line=dict(width=2.5))
                st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

            with c4:
                st.markdown('<div class="section-title">📅 Study Rhythm</div>', unsafe_allow_html=True)
                cal_data = filtered.assign(Day=filtered["Date"].dt.day_name()).groupby("Day")["Hours"].sum()
                cal_data = cal_data.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], fill_value=0).reset_index()
                fig4 = px.bar(cal_data, x="Day", y="Hours", color_discrete_sequence=["#22c55e"])
                dark_layout(fig4, height=280, show_legend=False)
                st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

            st.markdown("---")

            # Topic coverage
            st.markdown('<div class="section-title">📖 Topic Coverage</div>', unsafe_allow_html=True)
            topic_stats = filtered.groupby(["Subject", "Topic"], as_index=False).agg(
                Sessions=("ID", "count"), Hours=("Hours", "sum"),
                PYQs=("Attempted", "sum"), Accuracy=("Accuracy", "mean")
            ).sort_values("Hours", ascending=False)
            topic_stats["Hours"] = topic_stats["Hours"].round(1)
            topic_stats["Accuracy"] = topic_stats["Accuracy"].round(1)
            topic_stats["Status"] = topic_stats["Accuracy"].apply(
                lambda x: "🟢" if x >= 75 else ("🟡" if x >= 60 else "🔴"))
            render_html_table(topic_stats)

            st.download_button("📥 Export Insights CSV", filtered.to_csv(index=False), "study-insights.csv", "text/csv")


# ── Subject tracker companion for the merged tab ──
if page_clean == "Study Insights & Subjects":
    st.markdown("---")
    st.markdown('<div class="section-title">📖 Subject Performance</div>', unsafe_allow_html=True)
    combined_logs = get_all_daily_logs()
    if combined_logs:
        combined_df = logs_to_df(combined_logs)
        combined_stats = combined_df.groupby("Subject").agg(
            Attempted=("Attempted", "sum"), Accuracy=("Accuracy", "mean"),
            Hours=("Hours", "sum"), Sessions=("ID", "count")
        ).round(1).reset_index()
        combined_stats["Status"] = combined_stats["Accuracy"].apply(
            lambda value: "🔴 Weak" if value < 60 else ("🟡 Average" if value < 75 else "🟢 Strong")
        )
        render_html_table(combined_stats.sort_values("Accuracy", ascending=False))
        combined_subject = st.selectbox("Subject deep dive", SUBJECTS, key="merged_subject_deep_dive")
        combined_topics = combined_df[combined_df["Subject"] == combined_subject].groupby("Topic", as_index=False).agg(
            Hours=("Hours", "sum"), PYQs=("Attempted", "sum"),
            Accuracy=("Accuracy", "mean"), Sessions=("ID", "count")
        ).round(1).sort_values("Accuracy")
        render_html_table(combined_topics)
    else:
        st.info("Add study sessions to see subject performance.")


# ─────────────────────────────────────────────
#  PAGE: SUBJECT TRACKER
# ─────────────────────────────────────────────
elif page_clean == "Subject Tracker":
    st.title("📖 Subject Performance")

    logs = get_all_daily_logs()
    if logs:
        df = logs_to_df(logs)

        # Subject stats
        subj_stats = df.groupby("Subject").agg({"Attempted": "sum", "Accuracy": "mean", "Hours": "sum"}).round(1)
        subj_stats["Status"] = subj_stats["Accuracy"].apply(
            lambda x: "🔴 Weak" if x < 60 else ("🟡 Average" if x < 75 else "🟢 Strong"))
        subj_stats["Sessions"] = df.groupby("Subject")["ID"].count()

        # Summary metrics
        total_subj = len(subj_stats)
        strong_count = len(subj_stats[subj_stats["Accuracy"] >= 75])
        weak_count = len(subj_stats[subj_stats["Accuracy"] < 60])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("📚 Subjects Studied", total_subj)
        m2.metric("🟢 Strong (≥75%)", strong_count)
        m3.metric("🟡 Average (60-75%)", total_subj - strong_count - weak_count)
        m4.metric("🔴 Weak (<60%)", weak_count)

        st.markdown("---")

        c1, c2 = st.columns([1, 1.2])
        with c1:
            st.markdown('<div class="section-title">🕸️ Accuracy Radar</div>', unsafe_allow_html=True)
            subj_acc = subj_stats["Accuracy"].to_dict()
            rad_fig = create_radar_chart(subj_acc)
            st.plotly_chart(rad_fig, use_container_width=True, config={"displayModeBar": False})

        with c2:
            st.markdown('<div class="section-title">⏱️ Hours by Subject</div>', unsafe_allow_html=True)
            subj_h = subj_stats.reset_index().sort_values("Hours")
            fig_h = px.bar(subj_h, x="Hours", y="Subject", orientation="h",
                            color="Accuracy", color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"],
                            range_color=[0, 100])
            dark_layout(fig_h, height=340)
            st.plotly_chart(fig_h, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---")

        st.markdown('<div class="section-title">📊 Full Subject Table</div>', unsafe_allow_html=True)
        render_html_table(subj_stats.reset_index().sort_values("Accuracy", ascending=False))

        # Weak area warning
        weak_subjects = subj_stats[subj_stats["Accuracy"] < 60]
        if not weak_subjects.empty:
            st.markdown("---")
            st.markdown('<div class="section-title">⚠️ Weak Areas — Immediate Focus Needed</div>', unsafe_allow_html=True)
            for subj, row in weak_subjects.iterrows():
                st.warning(f"**{subj}**: {row['Accuracy']:.1f}% accuracy · {int(row['Attempted'])} PYQs · {row['Hours']:.1f}h studied")
        else:
            st.success("🎉 No weak areas! All subjects above 60% accuracy!")

        # Subject deep-dive
        st.markdown("---")
        st.markdown('<div class="section-title">🔍 Subject Deep Dive</div>', unsafe_allow_html=True)
        selected_subject = st.selectbox("Select Subject", SUBJECTS)
        subj_df = df[df["Subject"] == selected_subject]
        if not subj_df.empty:
            topic_data = subj_df.groupby("Topic").agg(
                Hours=("Hours", "sum"), PYQs=("Attempted", "sum"),
                Accuracy=("Accuracy", "mean"), Sessions=("ID", "count")
            ).reset_index().sort_values("Accuracy")
            topic_data["Accuracy"] = topic_data["Accuracy"].round(1)
            fig_topic = px.bar(topic_data, x="Topic", y="Accuracy",
                                color="Accuracy",
                                color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"],
                                range_color=[0, 100], text="Accuracy")
            fig_topic.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            dark_layout(fig_topic, height=300)
            st.plotly_chart(fig_topic, use_container_width=True, config={"displayModeBar": False})
            render_html_table(topic_data)
        else:
            st.info(f"No data for {selected_subject} yet.")
    else:
        st.info("No data yet. Start with Daily Entry!")

    # ── Subject tracker companion ──
    st.markdown("---")
    st.markdown('<div class="section-title">📖 Subject Performance</div>', unsafe_allow_html=True)
    subject_logs = get_all_daily_logs()
    if subject_logs:
        subject_df = logs_to_df(subject_logs)
        subject_stats = subject_df.groupby("Subject").agg(
            Attempted=("Attempted", "sum"), Accuracy=("Accuracy", "mean"), Hours=("Hours", "sum"), Sessions=("ID", "count")
        ).round(1).reset_index()
        subject_stats["Status"] = subject_stats["Accuracy"].apply(
            lambda value: "🔴 Weak" if value < 60 else ("🟡 Average" if value < 75 else "🟢 Strong")
        )
        render_html_table(subject_stats.sort_values("Accuracy", ascending=False))
        selected_subject_compact = st.selectbox("Subject deep dive", SUBJECTS, key="combined_subject_select")
        selected_rows = subject_df[subject_df["Subject"] == selected_subject_compact]
        if not selected_rows.empty:
            deep_dive = selected_rows.groupby("Topic", as_index=False).agg(
                Hours=("Hours", "sum"), PYQs=("Attempted", "sum"), Accuracy=("Accuracy", "mean"), Sessions=("ID", "count")
            ).round(1).sort_values("Accuracy")
            render_html_table(deep_dive)
    else:
        st.info("Add study sessions to see subject performance.")


# ─────────────────────────────────────────────
#  PAGE: GLOBAL SEARCH
# ─────────────────────────────────────────────
elif page_clean == "Global Search":
    st.title("🔎 Global Search")
    st.caption("Search subjects, topics, notes, deadlines, study sessions, planner items, tests, and focus sessions.")

    search_query = st.text_input("Search everything", placeholder="Try a subject, topic, note, or task...")
    if search_query.strip():
        query = search_query.casefold().strip()
        search_rows = []

        for row in get_all_daily_logs():
            values = [str(row[index]) for index in (1, 2, 3, 8)]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Study session", "Date": str(row[1]), "Subject": str(row[2]),
                    "Title": str(row[3]), "Details": f"{row[4]}h · {row[5]} PYQs · {row[8]}"
                })

        for note in get_all_notes():
            values = [str(note.get("subject", "")), str(note.get("topic", "")), str(note.get("notes", ""))]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Note", "Date": str(note.get("updated_date", ""))[:10],
                    "Subject": str(note.get("subject", "")), "Title": str(note.get("topic", "")),
                    "Details": str(note.get("notes", ""))[:100]
                })

        for deadline in get_all_topic_deadlines():
            values = [str(deadline["subject"]), str(deadline["topic"]), str(deadline["notes"])]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Deadline", "Date": str(deadline["deadline"]), "Subject": str(deadline["subject"]),
                    "Title": str(deadline["topic"] or "Subject deadline"),
                    "Details": "Complete" if deadline["completed"] else "Open"
                })

        for event in get_all_planner_events():
            values = [str(event["subject"]), str(event["topic"]), str(event["note"])]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Planned session", "Date": str(event["event_date"]), "Subject": str(event["subject"]),
                    "Title": str(event["topic"]), "Details": f"{event['hours']}h planned"
                })

        for focus in get_all_pomodoro_sessions():
            values = [str(focus["subject"]), str(focus["topic"])]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Focus session", "Date": str(focus["date"]), "Subject": str(focus["subject"]),
                    "Title": str(focus["topic"] or "Focus session"), "Details": f"{focus['duration_minutes']} minutes"
                })

        for test in get_all_mock_tests():
            values = [str(test[1]), str(test[5])]
            if any(query in value.casefold() for value in values):
                search_rows.append({
                    "Type": "Mock test", "Date": str(test[1]), "Subject": "Mixed",
                    "Title": "Mock test", "Details": f"Score {test[2]} · Accuracy {test[3]}% · Weak: {test[5]}"
                })

        result_df = pd.DataFrame(search_rows, columns=["Type", "Date", "Subject", "Title", "Details"])
        st.caption(f"{len(result_df)} result(s)")
        render_html_table(result_df)
    else:
        st.info("Enter a search term to search the whole tracker.")


# ─────────────────────────────────────────────
#  PAGE: CALENDAR & TIMELINE
# ─────────────────────────────────────────────
elif page_clean in ("Calendar & Timeline", "Calendar & Planner"):
    st.title("🗓️ Calendar & Timeline")
    st.caption("Plan your study week, check upcoming deadlines, and review study activity in one place.")

    today = datetime.now().date()

    # ── Month navigation via session state ──
    if "cal_month_offset" not in st.session_state:
        st.session_state["cal_month_offset"] = 0

    nav_left, nav_mid, nav_right, _, type_filter_col = st.columns([0.5, 2, 0.5, 0.3, 3])
    with nav_left:
        if st.button("◀", key="cal_prev_month", help="Previous month"):
            st.session_state["cal_month_offset"] -= 1
            st.rerun()
    with nav_mid:
        base = today.replace(day=1)
        offset = st.session_state["cal_month_offset"]
        # compute month_start from offset
        import calendar as _cal_mod
        y, m = divmod(base.month - 1 + offset, 12)
        nav_year = base.year + y
        nav_month = m + 1
        month_start = date(nav_year, nav_month, 1)
        month_end = month_start.replace(day=_cal_mod.monthrange(nav_year, nav_month)[1])
        is_current_month = (month_start.year == today.year and month_start.month == today.month)
        today_badge = ' <span style="background:var(--accent);color:#fff;font-size:0.6rem;border-radius:100px;padding:1px 8px;margin-left:8px;vertical-align:middle;font-weight:700;">TODAY</span>' if is_current_month else ""
        st.markdown(
            f'<div style="font-family:\'Sora\',sans-serif;font-size:1.4rem;font-weight:700;color:var(--text);padding:4px 0;letter-spacing:-0.02em;">'
            f'{month_start.strftime("%B %Y")}{today_badge}</div>',
            unsafe_allow_html=True
        )
    with nav_right:
        if st.button("▶", key="cal_next_month", help="Next month"):
            st.session_state["cal_month_offset"] += 1
            st.rerun()

    # ── Collect events ──
    calendar_events = []
    for event in get_all_planner_events():
        event_date = datetime.strptime(str(event["event_date"]), "%Y-%m-%d").date()
        if month_start <= event_date <= month_end:
            event_kind = "Completed" if event["completed"] else "Planned"
            calendar_events.append({
                "date": event_date, "title": f"Plan: {event['topic']}",
                "description": f"{event['subject']} · {event['hours']}h", "kind": event_kind,
                "uid": f"plan-{event['id']}"
            })
    for log in get_all_daily_logs():
        event_date = datetime.strptime(str(log[1])[:10], "%Y-%m-%d").date()
        if month_start <= event_date <= month_end:
            calendar_events.append({
                "date": event_date, "title": f"Study: {log[3]}",
                "description": f"{log[2]} · {log[4]}h", "kind": "Study",
                "uid": f"study-{log[0]}"
            })
    for deadline in get_all_topic_deadlines():
        event_date = datetime.strptime(str(deadline["deadline"]), "%Y-%m-%d").date()
        if month_start <= event_date <= month_end:
            calendar_events.append({
                "date": event_date, "title": f"Deadline: {deadline['subject']}",
                "description": str(deadline["topic"] or "Subject deadline"), "kind": "Deadline",
                "uid": f"deadline-{deadline['id']}"
            })
    for test in get_all_mock_tests():
        event_date = datetime.strptime(str(test[1])[:10], "%Y-%m-%d").date()
        if month_start <= event_date <= month_end:
            calendar_events.append({
                "date": event_date, "title": "Mock test", "description": f"Score {test[2]} · {test[3]}% accuracy",
                "kind": "Test", "uid": f"mock-{test[0]}"
            })
    for focus in get_all_pomodoro_sessions():
        event_date = datetime.strptime(str(focus["date"])[:10], "%Y-%m-%d").date()
        if month_start <= event_date <= month_end:
            calendar_events.append({
                "date": event_date, "title": f"Focus: {focus['subject']}",
                "description": f"{focus['duration_minutes']} min · {focus['topic'] or 'Focus session'}",
                "kind": "Focus", "uid": f"focus-{focus['id']}"
            })

    # ── Kind styling ──
    kind_labels = {
        "Planned":   ("📌", "#a78bfa", "rgba(167,139,250,0.15)"),
        "Completed": ("✅", "#22c55e", "rgba(34,197,94,0.15)"),
        "Study":     ("📚", "#67e8f9", "rgba(103,232,249,0.15)"),
        "Deadline":  ("⏳", "#fcd34d", "rgba(252,211,77,0.15)"),
        "Test":      ("🧪", "#fca5a5", "rgba(252,165,165,0.15)"),
        "Focus":     ("🍅", "#86efac", "rgba(134,239,172,0.15)"),
    }
    event_types = list(kind_labels)

    with type_filter_col:
        selected_types = st.multiselect(
            "Filter events", event_types, default=event_types,
            format_func=lambda kind: f"{kind_labels[kind][0]} {kind}", key="calendar_event_types"
        )

    visible_events = [ev for ev in calendar_events if ev["kind"] in selected_types]
    visible_by_date: dict = {}
    for ev in visible_events:
        visible_by_date.setdefault(ev["date"], []).append(ev)

    # ── Stats row ──
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    mc = st.columns(5)
    mc[0].metric("📅 Total", len(visible_events))
    mc[1].metric("📌 Planned", sum(ev["kind"] == "Planned" for ev in visible_events))
    mc[2].metric("✅ Completed", sum(ev["kind"] in {"Completed", "Study"} for ev in visible_events))
    mc[3].metric("🍅 Focus", sum(ev["kind"] == "Focus" for ev in visible_events))
    mc[4].metric("⏳ Deadlines", sum(ev["kind"] == "Deadline" for ev in visible_events))

    st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)

    # ── Build Google Calendar-style HTML grid ──
    month_grid = pycalendar.monthcalendar(month_start.year, month_start.month)
    WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    dow_headers = "".join(
        f'<div class="gcal-dow{"  weekend" if i >= 5 else ""}">{d}</div>'
        for i, d in enumerate(WEEKDAYS)
    )

    cells_html = []
    for week in month_grid:
        for dow, day in enumerate(week):
            if day == 0:
                cells_html.append('<div class="gcal-cell empty-cell"></div>')
                continue
            cell_date = month_start.replace(day=day)
            is_today = (cell_date == today)
            is_weekend = dow >= 5

            # Date number badge
            num_cls = "gcal-date-num"
            if is_today:
                num_cls += " today-num"
            elif is_weekend:
                num_cls += " weekend-num"
            date_badge = f'<div class="{num_cls}">{day}</div>'

            # Event pills (up to 3 visible)
            day_events = visible_by_date.get(cell_date, [])
            pills = []
            for ev in day_events[:3]:
                icon, color, bg = kind_labels.get(ev["kind"], ("•", "#c9d1d9", "rgba(201,209,217,0.1)"))
                safe_title = _html.escape(ev["title"])
                safe_desc  = _html.escape(ev["description"])
                pills.append(
                    f'<div class="gcal-pill" style="background:{bg};color:{color};" title="{safe_desc}">'
                    f'<span class="pill-icon">{icon}</span>{safe_title}'
                    f'</div>'
                )
            overflow = len(day_events) - 3
            if overflow > 0:
                pills.append(f'<div class="gcal-more">+{overflow} more</div>')

            cells_html.append(
                f'<div class="gcal-cell">'
                f'{date_badge}'
                f'{"".join(pills)}'
                f'</div>'
            )

    legend_items = "".join(
        f'<span class="gcal-legend-item"><span class="gcal-legend-dot" style="background:{color};"></span>{icon} {kind}</span>'
        for kind, (icon, color, _) in kind_labels.items()
    )

    calendar_html = f"""
    <div class="gcal-wrapper">
      <div class="gcal-grid">
        {dow_headers}
        {"".join(cells_html)}
      </div>
      <div class="gcal-legend">{legend_items}</div>
    </div>
    """
    st.markdown(calendar_html, unsafe_allow_html=True)
    st.caption(f"{len(visible_events)} event(s) · {month_start.strftime('%B %Y')}")

    st.markdown('<div style="height:4px;"></div>', unsafe_allow_html=True)

    # ── Agenda panel ──
    active_month_key = month_start.strftime("%Y-%m")
    if st.session_state.get("_calendar_agenda_month") != active_month_key:
        st.session_state["calendar_agenda_date"] = min(max(today, month_start), month_end)
        st.session_state["_calendar_agenda_month"] = active_month_key

    agenda_date = st.date_input(
        "📋 Agenda for", value=min(max(today, month_start), month_end),
        min_value=month_start, max_value=month_end, key="calendar_agenda_date"
    )
    agenda_events = visible_by_date.get(agenda_date, [])

    st.markdown(
        f'<div class="gcal-agenda-header">📋 {agenda_date.strftime("%A, %B %d, %Y")}'
        f'<span style="color:var(--muted);font-size:0.8rem;font-weight:400;margin-left:10px;">'
        f'{len(agenda_events)} event{"s" if len(agenda_events) != 1 else ""}</span></div>',
        unsafe_allow_html=True
    )

    if agenda_events:
        for ev in agenda_events:
            icon, color, bg = kind_labels.get(ev["kind"], ("•", "#c9d1d9", "rgba(201,209,217,0.1)"))
            st.markdown(
                f'<div class="gcal-agenda-card">'
                f'  <div class="gcal-agenda-pill-bar" style="background:{color};"></div>'
                f'  <div style="flex:1;min-width:0;">'
                f'    <div class="gcal-agenda-title">{icon} {_html.escape(ev["title"])}</div>'
                f'    <div class="gcal-agenda-meta">{_html.escape(ev["description"])}</div>'
                f'  </div>'
                f'  <span class="gcal-agenda-badge" style="background:{bg};color:{color};">'
                f'    {_html.escape(ev["kind"])}'
                f'  </span>'
                f'</div>',
                unsafe_allow_html=True
            )
    else:
        st.info("No events on this day. Use the Planner Calendar to add study sessions.")

    # ── Export buttons ──
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    download_col, deadline_col = st.columns(2)
    with download_col:
        st.download_button(
            "📥 Export month (.ics)", build_ics(calendar_events),
            f"calendar-{month_start.strftime('%Y-%m')}.ics", "text/calendar"
        )
    with deadline_col:
        all_deadline_events = []
        for dl in get_all_topic_deadlines():
            dl_date = datetime.strptime(str(dl["deadline"]), "%Y-%m-%d").date()
            all_deadline_events.append({
                "date": dl_date,
                "title": f"Deadline: {dl['subject']}",
                "description": str(dl["topic"] or "Subject deadline"),
                "kind": "Deadline",
                "uid": f"deadline-{dl['id']}"
            })
        st.download_button(
            "⏳ Export all deadlines (.ics)", build_ics(all_deadline_events),
            "subject-deadlines.ics", "text/calendar"
        )



# ── Planner companion ──
if page_clean == "Calendar & Planner":
    st.markdown("---")
    st.markdown('<div class="section-title">📌 Your study plan</div>', unsafe_allow_html=True)
    planner_today = datetime.now().date()
    planner_week_date = st.date_input(
        "Show the week containing", value=planner_today, key="planner_week_date",
        help="Choose any date to jump to that week."
    )
    planner_start = planner_week_date - timedelta(days=planner_week_date.weekday())
    planner_end = planner_start + timedelta(days=6)
    st.caption(f"{planner_start.strftime('%A, %b %d')} – {planner_end.strftime('%A, %b %d, %Y')}")
    planner_events = get_planner_events_for_week(planner_start, planner_end)
    planner_rows = []
    for event in planner_events:
        planner_rows.append({
            "Date": str(event["event_date"]), "Subject": str(event["subject"]),
            "Task": str(event["topic"]), "Hours": float(event["hours"]),
            "Status": "Complete" if event["completed"] else "Planned"
        })
    planner_planned = sum(float(event["hours"]) for event in planner_events)
    planner_completed = sum(float(event["hours"]) for event in planner_events if event["completed"])
    planner_logs = get_all_daily_logs()
    planner_logged_hours = sum(
        float(log[4]) for log in planner_logs
        if planner_start <= date.fromisoformat(str(log[1])[:10]) <= planner_end
    )
    planner_focus_minutes = sum(
        int(session["duration_minutes"]) for session in get_all_pomodoro_sessions()
        if planner_start <= date.fromisoformat(str(session["date"])[:10]) <= planner_end
    )
    planner_p1, planner_p2, planner_p3, planner_p4 = st.columns(4)
    planner_p1.metric("Planned", f"{planner_planned:.1f}h")
    planner_p2.metric("Completed plan", f"{planner_completed:.1f}h")
    planner_p3.metric("Study logs", f"{planner_logged_hours:.1f}h")
    planner_p4.metric("Focus timer", f"{planner_focus_minutes // 60}h {planner_focus_minutes % 60}m")
    completion_ratio = (
        sum(bool(event["completed"]) for event in planner_events) / len(planner_events)
        if planner_events else 0.0
    )
    st.progress(completion_ratio)
    st.caption(
        f"{sum(bool(event['completed']) for event in planner_events)}/{len(planner_events)} planned sessions complete"
        if planner_events else "No sessions planned for this week yet."
    )
    if planner_rows:
        render_html_table(pd.DataFrame(planner_rows, columns=["Date", "Subject", "Task", "Hours", "Status"]))
    else:
        st.info("Nothing planned this week. Add a study block below, or choose another week to review.")

    with st.expander("➕ Add planned session", expanded=False):
        with st.form("merged_planner_add_form"):
            merged_plan_date = st.date_input("Date", planner_week_date, key="merged_plan_date")
            merged_plan_subject = st.selectbox("Subject", SUBJECTS, key="merged_plan_subject")
            merged_plan_task = st.text_input("What will you study?", placeholder="e.g., Revise OS processes")
            merged_plan_hours = st.number_input("Hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
            merged_plan_priority = st.selectbox("Priority", [1, 2, 3], format_func=lambda value: {1: "🔴 High", 2: "🟡 Medium", 3: "🟢 Low"}.get(value))
            merged_plan_note = st.text_input("Optional reminder")
            merged_plan_save = st.form_submit_button("💾 Add to plan", type="primary", use_container_width=True)
        if merged_plan_save:
            add_planner_event(
                str(merged_plan_date), merged_plan_subject,
                merged_plan_task.strip() or f"{merged_plan_subject} session",
                merged_plan_hours, merged_plan_priority, merged_plan_note.strip()
            )
            st.success("Planned session added.")
            st.rerun()
    for event in planner_events:
        control_col1, control_col2 = st.columns([5, 1])
        with control_col1:
            completed = st.checkbox(
                f"{'✓' if event['completed'] else '○'} {event['subject']} · {event['topic']}",
                value=bool(event["completed"]), key=f"merged_plan_done_{event['id']}"
            )
            if completed != bool(event["completed"]):
                set_planner_event_completion(event["id"], completed)
                if completed and get_log_by_event_id(event["id"]) is None:
                    add_daily_log_from_event(event["id"], event["event_date"], event["subject"], event["topic"], event["hours"])
                elif not completed:
                    delete_log_by_event_id(event["id"])
                st.rerun()
        with control_col2:
            if st.button("🗑️", key=f"merged_plan_delete_{event['id']}", help="Delete planned session"):
                delete_planner_event(event["id"])
                st.rerun()


# ─────────────────────────────────────────────
#  PAGE: DPP & TEST SERIES
# ─────────────────────────────────────────────
elif page_clean == "Deadlines":
    st.title("⏳ Subject Deadlines")
    st.caption("Set one completion deadline for each subject. Add or update it whenever your plan changes.")

    saved_deadlines = get_all_topic_deadlines()
    deadline_map = {}
    for row in saved_deadlines:
        if row["subject"] not in deadline_map or not row["topic"]:
            deadline_map[row["subject"]] = row
    subjects = list(dict.fromkeys(
        DEADLINE_SUBJECTS + [row["subject"] for row in saved_deadlines if row["subject"] != "Maths"]
    ))

    logs = get_all_daily_logs()
    progress_map = {}
    if logs:
        log_df = logs_to_df(logs)
        progress_df = log_df.groupby("Subject", as_index=False).agg(
            Sessions=("ID", "count"), Hours=("Hours", "sum")
        )
        progress_map = {row["Subject"]: row for _, row in progress_df.iterrows()}

    today = datetime.now().date()
    assigned_count = len(deadline_map)
    completed_count = sum(1 for row in deadline_map.values() if row["completed"])
    overdue_count = sum(
        1 for row in deadline_map.values()
        if not row["completed"] and datetime.strptime(row["deadline"], "%Y-%m-%d").date() < today
    )
    due_soon_count = sum(
        1 for row in deadline_map.values()
        if not row["completed"] and 0 <= (datetime.strptime(row["deadline"], "%Y-%m-%d").date() - today).days <= 7
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Subjects", len(subjects))
    m2.metric("Deadlines Set", f"{assigned_count}/{len(subjects)}")
    m3.metric("Completed", completed_count)
    m4.metric("Overdue", overdue_count, delta=f"{due_soon_count} due in 7 days" if due_soon_count else None,
              delta_color="inverse" if due_soon_count else "normal")

    st.markdown("---")
    left, right = st.columns([1, 1.35])

    with left:
        st.markdown('<div class="section-title">✏️ Add or edit a deadline</div>', unsafe_allow_html=True)
        selected_subject = st.selectbox("Subject", subjects, key="deadline_subject_select")
        current = deadline_map.get(selected_subject)
        current_date = today + timedelta(days=14)
        if current:
            try:
                current_date = datetime.strptime(current["deadline"], "%Y-%m-%d").date()
            except (TypeError, ValueError):
                pass

        with st.form("subject_deadline_form"):
            target_date = st.date_input("Estimated completion date", value=current_date)
            deadline_notes = st.text_area(
                "Plan note", value=str(current["notes"] or "") if current else "",
                placeholder="e.g., Revise concepts + solve 30 PYQs", height=90,
            )
            marked_complete = st.checkbox(
                "Mark this subject complete", value=bool(current["completed"]) if current else False,
            )
            save_deadline = st.form_submit_button("Save deadline", type="primary", use_container_width=True)

        if save_deadline:
            upsert_topic_deadline(selected_subject, "", target_date, deadline_notes, marked_complete)
            st.success(f"Saved deadline for {selected_subject}.")
            st.rerun()

        if current and st.button("🗑️ Delete this deadline", key="clear_subject_deadline", use_container_width=True):
            delete_topic_deadline(current["id"])
            st.success("Deadline cleared for this subject.")
            st.rerun()

    with right:
        st.markdown('<div class="section-title">Planning overview</div>', unsafe_allow_html=True)
        overview_rows = []
        for subject in subjects:
            saved = deadline_map.get(subject)
            progress = progress_map.get(subject)
            hours = float(progress["Hours"]) if progress is not None else 0.0
            sessions = int(progress["Sessions"]) if progress is not None else 0
            if saved:
                deadline_date = datetime.strptime(saved["deadline"], "%Y-%m-%d").date()
                if saved["completed"]:
                    status = "Complete"
                elif deadline_date < today:
                    status = "Overdue"
                elif (deadline_date - today).days <= 7:
                    status = "Due soon"
                else:
                    status = "Planned"
                deadline_label = deadline_date.strftime("%b %d, %Y")
            else:
                status, deadline_label = "No deadline", "—"
            days_left = (deadline_date - today).days if saved else None
            overview_rows.append({
                "Subject": subject, "Deadline": deadline_label,
                "Days Left": days_left, "Status": status,
                "Hours": round(hours, 1), "Sessions": sessions,
            })

        overview_df = pd.DataFrame(overview_rows)
        status_order = {"Overdue": 0, "Due soon": 1, "Planned": 2, "No deadline": 3, "Complete": 4}
        overview_df["_sort"] = overview_df["Status"].map(status_order)
        overview_df = overview_df.sort_values(["_sort", "Deadline", "Subject"]).drop(columns="_sort")
        status_filter = st.multiselect(
            "Show statuses", list(status_order), default=list(status_order), key="deadline_status_filter"
        )
        filtered_overview = overview_df[overview_df["Status"].isin(status_filter)]
        st.caption(f"Showing {len(filtered_overview)} of {len(overview_df)} subjects")
        render_html_table(filtered_overview)

    st.markdown("---")
    assigned_df = pd.DataFrame([row for row in overview_rows if row["Deadline"] != "—"])
    if not assigned_df.empty:
        st.markdown('<div class="section-title">Upcoming and overdue</div>', unsafe_allow_html=True)
        assigned_df = assigned_df.sort_values(["Status", "Days Left", "Subject"], na_position="last")
        render_html_table(assigned_df)
        st.download_button("📥 Export deadline plan", assigned_df.to_csv(index=False),
                           "subject-deadlines.csv", "text/csv")
    else:
        st.info("Set your first subject deadline to see the plan here.")

        if saved_deadlines:
            st.markdown("---")
            st.markdown('<div class="section-title">🗑️ Manage saved deadlines</div>', unsafe_allow_html=True)
            saved_options = {f"{row['subject']} · {row['deadline']}": row for row in deadline_map.values()}
            delete_label = st.selectbox(
                "Select a saved deadline to delete", list(saved_options), key="deadline_delete_select"
            )
            delete_target = saved_options[delete_label]
            st.caption(f"This removes the deadline for {delete_target['subject']}.")
            if st.button("🗑️ Delete selected deadline", type="secondary", key="delete_selected_deadline"):
                delete_topic_deadline(delete_target["id"])
                st.success("Deadline deleted.")
                st.rerun()


elif page_clean in ("DPP & Test Series", "Tests & DPP"):
    st.title("📋 DPP & Test Series")
    st.caption("Track daily practice papers and individual test-series attempts separately from full mocks.")

    st.markdown('<div class="section-title">📝 Pending DPPs</div>', unsafe_allow_html=True)
    pending_dpps = get_all_pending_dpps()
    with st.expander("➕ Note a pending DPP", expanded=not pending_dpps):
        with st.form("pending_dpp_form"):
            pc1, pc2 = st.columns(2)
            with pc1:
                pending_name = st.text_input("DPP name / number", placeholder="e.g., DPP 14")
                pending_series = st.text_input("Series name", placeholder="e.g., Made Easy")
                pending_subject = st.selectbox("Subject", ["Mixed / Full Syllabus"] + SUBJECTS, key="pending_dpp_subject")
            with pc2:
                pending_due = st.date_input("Due date", datetime.now().date(), key="pending_dpp_due")
                pending_notes = st.text_area("What needs to be done?", placeholder="e.g., Solve and review wrong answers", height=100)
            pending_submit = st.form_submit_button("📌 Add to pending list", type="primary", use_container_width=True)

    if pending_submit:
        if not pending_name.strip():
            st.error("Add a DPP name or number.")
        else:
            add_pending_dpp(pending_name.strip(), pending_series.strip(), pending_subject,
                            str(pending_due), pending_notes.strip())
            st.success("Pending DPP added.")
            st.rerun()

    if pending_dpps:
        pending_df = pd.DataFrame(
            pending_dpps,
            columns=["ID", "DPP", "Series", "Subject", "Due Date", "Notes", "Completed", "Created"]
        )
        pending_df["Due Date"] = pd.to_datetime(pending_df["Due Date"], errors="coerce")
        pending_df["Status"] = pending_df["Completed"].map({0: "Pending", 1: "Complete"})
        pending_open = pending_df[pending_df["Completed"] == 0]
        pending_m1, pending_m2 = st.columns(2)
        pending_m1.metric("Pending DPPs", len(pending_open))
        pending_m2.metric("Completed from list", int(pending_df["Completed"].sum()))
        pending_display = pending_df.copy()
        pending_display["Due Date"] = pending_display["Due Date"].dt.strftime("%b %d, %Y").fillna("No date")
        render_html_table(pending_display[["DPP", "Series", "Subject", "Due Date", "Status", "Notes"]])

        pending_options = {
            f"{row['DPP']} · {row['Series'] or 'No series'} · {row['Due Date'].strftime('%b %d, %Y') if pd.notna(row['Due Date']) else 'No date'}": row
            for _, row in pending_df.iterrows()
        }
        with st.expander("✅ Manage pending DPPs"):
            pending_label = st.selectbox("Select DPP", list(pending_options), key="pending_dpp_select")
            pending_entry = pending_options[pending_label]
            action_col1, action_col2 = st.columns(2)
            with action_col1:
                mark_complete = st.button(
                    "↩️ Mark pending" if pending_entry["Completed"] else "✅ Mark complete",
                    key="pending_dpp_toggle", use_container_width=True
                )
            with action_col2:
                remove_pending = st.button("🗑️ Delete DPP", key="pending_dpp_delete", use_container_width=True)
            if mark_complete:
                set_pending_dpp_completed(int(pending_entry["ID"]), not bool(pending_entry["Completed"]))
                st.rerun()
            if remove_pending:
                delete_pending_dpp(int(pending_entry["ID"]))
                st.rerun()
    else:
        st.info("No pending DPPs noted yet. Add one above so it stays visible until completed.")

    with st.expander("➕ Add Practice Test", expanded=True):
        with st.form("practice_test_form"):
            fc1, fc2 = st.columns(2)
            with fc1:
                p_date = st.date_input("Test date", datetime.now())
                p_type = st.selectbox("Type", ["DPP", "Individual Test Series"])
                p_series = st.text_input("Series name", placeholder="e.g., Made Easy, ACE, Self practice")
                p_test_name = st.text_input("Test name / number", placeholder="e.g., DPP 12 or Test 04")
                p_subject = st.selectbox("Subject", ["Mixed / Full Syllabus"] + SUBJECTS)
            with fc2:
                p_score = st.number_input("Score", min_value=0.0, step=0.5)
                p_max = st.number_input("Maximum score", min_value=0.5, value=100.0, step=0.5)
                p_time = st.number_input("Time taken (minutes)", min_value=0, step=5)
                p_notes = st.text_area("Notes", placeholder="What went well? What to revise?", height=110)
            submitted = st.form_submit_button("💾 Save Practice Test", type="primary", use_container_width=True)

    if submitted:
        if not p_series.strip() or not p_test_name.strip():
            st.error("Add a series name and test name.")
        elif p_score > p_max:
            st.error("Score cannot exceed maximum score.")
        else:
            add_practice_test(str(p_date), p_type, p_series.strip(), p_test_name.strip(), p_subject, p_score, p_max, p_time, p_notes.strip())
            st.success("✅ Practice test saved.")
            st.rerun()

    practice_tests = get_all_practice_tests()
    if practice_tests:
        pdf = pd.DataFrame(practice_tests, columns=["ID", "Date", "Type", "Series", "Test", "Subject", "Score", "Max Score", "Accuracy", "Time (min)", "Notes"])
        pdf["Date"] = pd.to_datetime(pdf["Date"])
        pdf["Type"] = pdf["Type"].replace({"Individual Test Series": "Test Series"})

        st.markdown("---")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Attempts", len(pdf))
        m2.metric("Avg Accuracy", f"{pdf['Accuracy'].mean():.1f}%")
        m3.metric("Best Score", f"{pdf['Accuracy'].max():.1f}%")
        m4.metric("Total Time", f"{pdf['Time (min)'].sum():.0f} min")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="section-title">📈 Progress Over Time</div>', unsafe_allow_html=True)
            fig_prog = px.line(pdf.sort_values("Date"), x="Date", y="Accuracy", color="Type",
                                markers=True, color_discrete_sequence=["#7c3aed", "#06b6d4"])
            fig_prog.add_hline(y=75, line_dash="dot", line_color="rgba(34,197,94,0.5)")
            dark_layout(fig_prog, height=300)
            st.plotly_chart(fig_prog, use_container_width=True, config={"displayModeBar": False})

        with c2:
            st.markdown('<div class="section-title">📊 DPP vs Test Series</div>', unsafe_allow_html=True)
            type_stats = pdf.groupby("Type", as_index=False).agg(Attempts=("ID", "count"), Accuracy=("Accuracy", "mean"))
            fig_type = px.bar(type_stats, x="Type", y="Accuracy", color="Type", text="Attempts",
                               color_discrete_sequence=["#7c3aed", "#06b6d4"])
            fig_type.update_traces(texttemplate="%{text} attempts", textposition="outside")
            dark_layout(fig_type, height=300, show_legend=False)
            st.plotly_chart(fig_type, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---")
        st.markdown('<div class="section-title">📋 All Practice Tests</div>', unsafe_allow_html=True)
        display_pdf = pdf.copy()
        display_pdf["Date"] = display_pdf["Date"].dt.date
        display_pdf["Accuracy"] = display_pdf["Accuracy"].round(1)
        render_html_table(display_pdf[["ID", "Date", "Type", "Series", "Test", "Subject", "Score", "Max Score", "Accuracy", "Time (min)", "Notes"]])

        st.download_button("📥 Export CSV", display_pdf.to_csv(index=False), "dpp-tests.csv", "text/csv")

        practice_options = {
            f"#{int(row['ID'])} · {row['Date'].strftime('%b %d, %Y')} · {row['Type']} · {row['Test']}": row
            for _, row in pdf.iterrows()
        }
        with st.expander("✏️ Edit or delete a practice test"):
            selected_label = st.selectbox("Select entry", list(practice_options), key="practice_entry_select")
            selected_entry = practice_options[selected_label]
            selected_date = selected_entry["Date"].date()
            with st.form("edit_practice_test_form"):
                ec1, ec2 = st.columns(2)
                with ec1:
                    edit_date = st.date_input("Test date", selected_date, key="edit_practice_date")
                    edit_type = st.selectbox("Type", ["DPP", "Test Series"],
                                             index=["DPP", "Test Series"].index(selected_entry["Type"]),
                                             key="edit_practice_type")
                    edit_series = st.text_input("Series name", value=str(selected_entry["Series"]), key="edit_practice_series")
                    edit_test = st.text_input("Test name / number", value=str(selected_entry["Test"]), key="edit_practice_name")
                    edit_subject = st.selectbox("Subject", ["Mixed / Full Syllabus"] + SUBJECTS,
                                                index=(["Mixed / Full Syllabus"] + SUBJECTS).index(selected_entry["Subject"]),
                                                key="edit_practice_subject")
                with ec2:
                    edit_score = st.number_input("Score", min_value=0.0, value=float(selected_entry["Score"]), step=0.5, key="edit_practice_score")
                    edit_max = st.number_input("Maximum score", min_value=0.5, value=float(selected_entry["Max Score"]), step=0.5, key="edit_practice_max")
                    edit_time = st.number_input("Time taken (minutes)", min_value=0, value=int(selected_entry["Time (min)"]), step=5, key="edit_practice_time")
                    edit_notes = st.text_area("Notes", value=str(selected_entry["Notes"] or ""), height=110, key="edit_practice_notes")
                save_edit, delete_entry = st.columns(2)
                with save_edit:
                    update_entry = st.form_submit_button("💾 Save changes", type="primary", use_container_width=True)
                with delete_entry:
                    confirm_delete = st.form_submit_button("🗑️ Delete this entry", use_container_width=True)

            if update_entry:
                if not edit_series.strip() or not edit_test.strip():
                    st.error("Series name and test name are required.")
                elif edit_score > edit_max:
                    st.error("Score cannot exceed maximum score.")
                else:
                    database_type = "Individual Test Series" if edit_type == "Test Series" else edit_type
                    update_practice_test(int(selected_entry["ID"]), str(edit_date), database_type, edit_series.strip(),
                                         edit_test.strip(), edit_subject, edit_score, edit_max, edit_time, edit_notes.strip())
                    st.success("Practice test updated.")
                    st.rerun()
            if confirm_delete:
                delete_practice_test(int(selected_entry["ID"]))
                st.success("Practice test deleted.")
                st.rerun()
    else:
        st.info("No practice tests yet. Add your first one above!")

    if page_clean == "Tests & DPP":
        st.markdown("---")
        st.markdown('<div class="section-title">➕ Add Mock Test</div>', unsafe_allow_html=True)
        with st.form("merged_mock_form"):
            merged_mock_date = st.date_input("Test date", datetime.now(), key="merged_mock_date")
            m1, m2 = st.columns(2)
            with m1:
                merged_mock_score = st.number_input("Score", min_value=0.0, max_value=100.0, step=0.5, key="merged_mock_score")
                merged_mock_accuracy = st.number_input("Accuracy (%)", min_value=0.0, max_value=100.0, step=0.5, key="merged_mock_accuracy")
                merged_mock_correct = st.number_input("Correct answers", min_value=0, step=1, key="merged_mock_correct")
                merged_mock_marks = st.number_input("Marks obtained", min_value=0.0, step=0.5, key="merged_mock_marks")
            with m2:
                merged_mock_time = st.number_input("Time taken (minutes)", min_value=0, step=10, key="merged_mock_time")
                merged_mock_completion = st.text_input("Time of completion", placeholder="e.g. 2h 10m or 02:10:00", key="merged_mock_completion")
                merged_mock_wrong = st.number_input("Wrong answers", min_value=0, step=1, key="merged_mock_wrong")
                merged_mock_lost = st.number_input("Marks lost", min_value=0.0, step=0.5, key="merged_mock_lost")
            merged_mock_weak = st.text_input("Weak subjects", key="merged_mock_weak")
            merged_mock_skipped = st.number_input("Questions skipped", min_value=0, step=1, key="merged_mock_skipped")
            merged_mock_mistakes = st.number_input("Silly mistakes", min_value=0, step=1, key="merged_mock_mistakes")
            merged_mock_save = st.form_submit_button("💾 Save mock test", type="primary")
        if merged_mock_save:
            add_mock_test(
                str(merged_mock_date), merged_mock_score, merged_mock_accuracy, merged_mock_time,
                merged_mock_weak, merged_mock_mistakes,
                correct_answers=int(merged_mock_correct),
                marks_obtained=float(merged_mock_marks),
                wrong_answers=int(merged_mock_wrong),
                marks_lost=float(merged_mock_lost),
                questions_skipped=int(merged_mock_skipped),
                time_of_completion=str(merged_mock_completion).strip(),
            )
            st.success("Mock test saved.")
            st.rerun()

        st.markdown('<div class="section-title">🧪 Mock Test Summary</div>', unsafe_allow_html=True)
        combined_mock_tests = get_all_mock_tests()
        if combined_mock_tests:
            combined_mock_df = pd.DataFrame(
                combined_mock_tests,
                columns=[
                    "ID", "Date", "Score", "Accuracy", "Time (min)", "Weak Subjects", "Silly Mistakes",
                    "Correct Answers", "Marks Obtained", "Wrong Answers", "Marks Lost",
                    "Questions Skipped", "Time of Completion"
                ]
            )
            mock_m1, mock_m2, mock_m3 = st.columns(3)
            mock_m1.metric("Mock Tests", len(combined_mock_df))
            mock_m2.metric("Average Score", f"{combined_mock_df['Score'].mean():.1f}")
            mock_m3.metric("Average Accuracy", f"{combined_mock_df['Accuracy'].mean():.1f}%")
            combined_mock_df["Result"] = combined_mock_df["Accuracy"].apply(
                lambda value: "🟢 Strong" if value >= 75 else ("🟡 Average" if value >= 60 else "🔴 Weak")
            )
            render_html_table(combined_mock_df[
                ["ID", "Date", "Score", "Accuracy", "Result", "Correct Answers", "Marks Obtained",
                 "Wrong Answers", "Marks Lost", "Questions Skipped", "Time of Completion", "Weak Subjects"]
            ])
            delete_mock_id = st.selectbox("Delete mock test", combined_mock_df["ID"].astype(int).tolist(), key="merged_delete_mock")
            if st.button("🗑️ Delete selected mock test", key="merged_delete_mock_button"):
                delete_mock_test(delete_mock_id)
                st.rerun()
        else:
            st.info("No mock tests recorded yet.")


# ─────────────────────────────────────────────
#  PAGE: MOCK TEST TRACKER
# ─────────────────────────────────────────────
elif page_clean == "Mock Test Tracker":
    st.title("🧪 Mock Test Tracker")

    # Goal setting
    st.markdown('<div class="section-title">🎯 Performance Goals</div>', unsafe_allow_html=True)
    gc1, gc2, gc3 = st.columns(3)
    with gc1:
        target_score = st.number_input("Target Score (/100)", min_value=0.0, max_value=100.0, step=1.0, value=85.0)
    with gc2:
        target_accuracy = st.number_input("Target Accuracy (%)", min_value=0.0, max_value=100.0, step=1.0, value=80.0)
    with gc3:
        target_time = st.number_input("Target Time (minutes)", min_value=0, step=10, value=180)

    st.markdown("---")

    with st.expander("➕ Add Mock Test", expanded=False):
        mc1, mc2 = st.columns(2)
        with mc1:
            test_date = st.date_input("Test Date", datetime.now())
            mock_score = st.number_input("Score (out of 100)", min_value=0.0, max_value=100.0, step=0.5)
            mock_accuracy = st.number_input("Accuracy (%)", min_value=0.0, max_value=100.0, step=0.5)
            mock_correct = st.number_input("Correct Answers", min_value=0, step=1)
            mock_marks = st.number_input("Marks Obtained", min_value=0.0, step=0.5)
        with mc2:
            mock_time = st.number_input("Time Taken (minutes)", min_value=0, step=10)
            mock_completion = st.text_input("Time of Completion", placeholder="e.g. 2h 10m or 02:10:00")
            mock_wrong = st.number_input("Wrong Answers", min_value=0, step=1)
            mock_lost = st.number_input("Marks Lost", min_value=0.0, step=0.5)
            mock_weak = st.text_input("Weak Subjects (comma-separated)", placeholder="e.g., OS, DBMS, Algo")
        mock_skipped = st.number_input("Questions Skipped", min_value=0, step=1)
        mock_mistakes = st.number_input("Silly Mistakes", min_value=0, step=1)

        if st.button("💾 Save Mock Test", type="primary", use_container_width=True):
            add_mock_test(
                str(test_date), mock_score, mock_accuracy, mock_time, mock_weak, mock_mistakes,
                correct_answers=int(mock_correct),
                marks_obtained=float(mock_marks),
                wrong_answers=int(mock_wrong),
                marks_lost=float(mock_lost),
                questions_skipped=int(mock_skipped),
                time_of_completion=str(mock_completion).strip(),
            )
            st.success("✅ Mock test saved!")
            st.balloons()
            st.rerun()

    tests = get_all_mock_tests()
    if tests:
        dft = pd.DataFrame(tests, columns=["ID", "Date", "Score", "Accuracy", "Time (min)", "Weak Subjects", "Silly Mistakes"])
        dft["Date"] = pd.to_datetime(dft["Date"])
        dft = dft.sort_values("Date")

        avg_score = dft["Score"].mean()
        best_score = dft["Score"].max()
        avg_accuracy = dft["Accuracy"].mean()
        avg_mistakes = dft["Silly Mistakes"].mean()
        if len(dft) > 1:
            improvement = ((dft["Score"].iloc[-1] - dft["Score"].iloc[0]) / max(1, dft["Score"].iloc[0])) * 100
        else:
            improvement = 0
        score_std = dft["Score"].std() if len(dft) > 1 else 0
        consistency = max(0, 100 - score_std * 5)
        rating = "🌟 Excellent" if avg_score >= 85 else ("⭐ Very Good" if avg_score >= 75 else ("👍 Good" if avg_score >= 65 else ("📈 Average" if avg_score >= 50 else "⚠️ Needs Work")))

        # Goal progress
        st.markdown('<div class="section-title">🎯 Goal Progress</div>', unsafe_allow_html=True)
        gp1, gp2, gp3, gp4 = st.columns(4)
        gp1.metric("Avg Score", f"{avg_score:.1f}/100", delta=f"{((avg_score/target_score)*100):.0f}% of goal")
        gp2.metric("Best Score", f"{best_score:.1f}/100")
        gp3.metric("Avg Accuracy", f"{avg_accuracy:.1f}%", delta=f"{improvement:+.1f}% trend")
        gp4.metric("Consistency", f"{consistency:.1f}%")

        score_prog = min(1.0, avg_score / target_score)
        st.progress(score_prog)

        st.markdown("---")

        # Charts
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="section-title">📈 Score & Accuracy Trend</div>', unsafe_allow_html=True)
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Scatter(x=dft["Date"], y=dft["Score"], mode="lines+markers",
                                            name="Score", line=dict(color="#7c3aed", width=2.5),
                                            marker=dict(size=7, color="#a78bfa")))
            fig_trend.add_trace(go.Scatter(x=dft["Date"], y=dft["Accuracy"], mode="lines+markers",
                                            name="Accuracy %", line=dict(color="#06b6d4", width=2.5),
                                            marker=dict(size=7, color="#67e8f9")))
            fig_trend.add_hline(y=target_score, line_dash="dot", line_color="rgba(239,68,68,0.5)",
                                  annotation_text=f"Target {target_score:.0f}", annotation_font_color="#ef4444")
            dark_layout(fig_trend, height=320)
            st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})

        with c2:
            st.markdown('<div class="section-title">❌ Silly Mistakes</div>', unsafe_allow_html=True)
            fig_mis = px.bar(dft, x="Date", y="Silly Mistakes", color_discrete_sequence=["#ef4444"])
            dark_layout(fig_mis, height=320)
            st.plotly_chart(fig_mis, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---")

        # Weak subjects analysis
        weak_list = []
        for w in dft["Weak Subjects"].dropna():
            if w.strip():
                weak_list.extend([s.strip() for s in w.split(",")])
        if weak_list:
            st.markdown('<div class="section-title">🔴 Recurring Weak Subjects</div>', unsafe_allow_html=True)
            wc = pd.Series(weak_list).value_counts().reset_index()
            wc.columns = ["Subject", "Frequency"]
            fig_w = px.bar(wc.head(8), x="Frequency", y="Subject", orientation="h",
                            color_discrete_sequence=["#ef4444"])
            dark_layout(fig_w, height=250, show_legend=False)
            st.plotly_chart(fig_w, use_container_width=True, config={"displayModeBar": False})
            st.warning(f"🎯 Focus: {', '.join(wc['Subject'].head(3).tolist())}")

        st.markdown("---")

        # Full table
        st.markdown('<div class="section-title">📋 All Mock Tests</div>', unsafe_allow_html=True)
        display_dft = dft.copy()
        display_dft["Date"] = display_dft["Date"].dt.strftime("%Y-%m-%d")
        display_dft["Result"] = display_dft["Score"].apply(
            lambda x: "🟢" if x >= target_score else ("🟡" if x >= target_score - 10 else "🔴"))
        render_html_table(display_dft[["ID", "Date", "Score", "Accuracy", "Time (min)", "Result", "Weak Subjects", "Silly Mistakes"]])

        col_ex, col_dl = st.columns([3, 2])
        with col_ex:
            st.download_button("📥 Export CSV", display_dft.to_csv(index=False), "mock_tests.csv", "text/csv")
        with col_dl:
            with st.expander("🗑️ Delete Test"):
                del_test_id = st.number_input("Test ID", min_value=1, value=1, key="del_mock")
                if st.button("Delete Mock Test", key="btn_del_mock"):
                    delete_mock_test(del_test_id)
                    st.success("Deleted.")
                    st.rerun()
    else:
        st.info("No mock tests yet. Add your first test above!")


# ─────────────────────────────────────────────
#  PAGE: PLANNER CALENDAR (KANBAN REBUILD)
# ─────────────────────────────────────────────
elif page_clean == "Planner Calendar":
    st.title("🗓️ Planner Calendar")
    st.caption("Plan your week as a Kanban board. Add sessions, mark them done, and track actual vs planned hours.")

    today = datetime.now().date()

    # ── Week Navigation ──
    if "planner_week_offset" not in st.session_state:
        st.session_state.planner_week_offset = 0

    week_monday = today - timedelta(days=today.weekday()) + timedelta(weeks=st.session_state.planner_week_offset)
    week_sunday = week_monday + timedelta(days=6)

    nav_col1, nav_col2, nav_col3 = st.columns([1, 3, 1])
    with nav_col1:
        if st.button("← Prev Week", use_container_width=True):
            st.session_state.planner_week_offset -= 1
            st.rerun()
    with nav_col2:
        week_label = fmt_week_range(week_monday)
        is_current = st.session_state.planner_week_offset == 0
        offset_label = ""
        if st.session_state.planner_week_offset < 0:
            offset_label = f"&nbsp;<span style='font-size:0.7rem;color:#6e7681;font-weight:400;'>{abs(st.session_state.planner_week_offset)} week{'s' if abs(st.session_state.planner_week_offset)>1 else ''} ago</span>"
        elif st.session_state.planner_week_offset > 0:
            offset_label = f"&nbsp;<span style='font-size:0.7rem;color:#6e7681;font-weight:400;'>in {st.session_state.planner_week_offset} week{'s' if st.session_state.planner_week_offset>1 else ''}</span>"
        this_week_badge = '&nbsp;<span class="today-badge">THIS WEEK</span>' if is_current else ""
        st.markdown(
            f"<h3 style='text-align:center;margin:0;'>{week_label}{this_week_badge}{offset_label}</h3>",
            unsafe_allow_html=True
        )
        if not is_current:
            if st.button("↩ Go to This Week", use_container_width=True):
                st.session_state.planner_week_offset = 0
                st.rerun()
    with nav_col3:
        if st.button("Next Week →", use_container_width=True):
            st.session_state.planner_week_offset += 1
            st.rerun()

    # Load events for this week
    events = get_planner_events_for_week(week_monday, week_sunday)
    ev_df = pd.DataFrame(events, columns=["ID", "Date", "Subject", "Topic", "Hours", "Priority", "Note", "Completed"]) if events else pd.DataFrame()

    # ── Week Summary Bar ──
    if not ev_df.empty:
        ev_df["Date"] = pd.to_datetime(ev_df["Date"]).dt.date
        total_planned = ev_df["Hours"].sum()
        total_sessions = len(ev_df)
        done_sessions = int(ev_df["Completed"].sum())
        done_pct = done_sessions / total_sessions if total_sessions > 0 else 0

        # Actual hours logged this week
        all_logs = get_all_daily_logs()
        if all_logs:
            log_df = logs_to_df(all_logs)
            week_logs = log_df[(log_df["Date"].dt.date >= week_monday) & (log_df["Date"].dt.date <= week_sunday)]
            actual_hours = week_logs["Hours"].sum()
        else:
            actual_hours = 0.0

        sum_c1, sum_c2, sum_c3, sum_c4 = st.columns(4)
        sum_c1.metric("📅 Planned Sessions", total_sessions)
        sum_c2.metric("✅ Completed", f"{done_sessions}/{total_sessions}")
        sum_c3.metric("⏱️ Planned Hours", f"{total_planned:.1f}h")
        sum_c4.metric("📖 Logged Hours", f"{actual_hours:.1f}h",
                       delta=f"{actual_hours - total_planned:+.1f}h vs planned")

        st.progress(done_pct)
        st.caption(f"{done_pct*100:.0f}% of planned sessions completed this week")
    else:
        st.info("No sessions planned for this week. Add your first session below!")

    # ── Add Session Form ──
    with st.expander("➕ Add Session to Plan", expanded=not bool(events)):
        with st.form("planner_add_form"):
            fc1, fc2, fc3 = st.columns([1.2, 1.5, 1])
            with fc1:
                plan_date = st.date_input("Date", today)
                plan_subject = st.selectbox("Subject", SUBJECTS)
            with fc2:
                plan_topic = st.text_input("Topic / Task", placeholder="e.g., Solve 30 OS PYQs on Deadlocks")
                plan_note = st.text_input("Note", placeholder="Why this? What to focus on?")
            with fc3:
                plan_hours = st.number_input("Hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
                plan_priority = st.selectbox("Priority", [1, 2, 3],
                                              format_func=lambda v: {1: "🔴 High", 2: "🟡 Medium", 3: "🟢 Low"}.get(v))
            add_session_btn = st.form_submit_button("Add to Calendar", type="primary", use_container_width=True)

    if add_session_btn:
        task_label = plan_topic.strip() or f"{plan_subject} session"
        add_planner_event(str(plan_date), plan_subject, task_label, plan_hours, plan_priority, plan_note.strip())
        st.success(f"✅ Session added to **{fmt_date(plan_date)}**")
        st.rerun()

    st.markdown("---")

    # ── Kanban Board ──
    days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    priority_map = {1: ("p-high", "🔴 High"), 2: ("p-medium", "🟡 Med"), 3: ("p-low", "🟢 Low")}
    subject_pill_colors = {}
    for i, s in enumerate(SUBJECTS):
        colors_cycle = ["pill-violet", "pill-cyan", "pill-green", "pill-amber", "pill-red"]
        subject_pill_colors[s] = colors_cycle[i % len(colors_cycle)]

    # Row 1: Mon–Thu
    st.markdown('<div class="section-title">📌 Weekly Board</div>', unsafe_allow_html=True)
    cols_row1 = st.columns(4)
    cols_row2 = st.columns(4)
    all_cols = [(days_of_week[i], cols_row1[i] if i < 4 else cols_row2[i - 4]) for i in range(7)]
    # Last column (index 3 in row2) will show a summary card
    all_cols_mapped = {day: col for day, col in all_cols}

    for i, (day_name, col) in enumerate(all_cols):
        day_date = week_monday + timedelta(days=i)
        is_today = day_date == today
        is_past = day_date < today

        # Filter sessions for this day
        if not ev_df.empty:
            day_events = ev_df[ev_df["Date"] == day_date]
        else:
            day_events = pd.DataFrame()

        day_hours = day_events["Hours"].sum() if not day_events.empty else 0.0
        day_done = int(day_events["Completed"].sum()) if not day_events.empty else 0
        day_total = len(day_events)

        with col:
            with st.container(border=True):
                # Column header with friendly date
                today_badge = ' <span class="today-badge">TODAY</span>' if is_today else ""
                past_dim = "color:#6e7681;" if is_past and not is_today else ""
                friendly_date = fmt_date_short(day_date)
                done_bar = f"{day_done}/{day_total} done" if day_total > 0 else "no sessions"
                st.markdown(f"""
                <div class="kanban-column-header {'today' if is_today else ''}">
                  <div class="kanban-col-day" style="{past_dim}">{day_name}{today_badge}</div>
                  <div class="kanban-col-date" style="{past_dim}">{friendly_date}</div>
                  <div class="kanban-col-hours">{day_hours:.1f}h · {done_bar}</div>
                </div>
                """, unsafe_allow_html=True)

                if day_events.empty:
                    st.markdown('<div style="color:#6e7681;font-size:0.78rem;padding:8px 0;text-align:center;">No sessions</div>', unsafe_allow_html=True)
                else:
                    for _, ev in day_events.iterrows():
                        p_cls, p_lbl = priority_map.get(int(ev["Priority"]), ("p-low", "🟢 Low"))
                        subj_cls = subject_pill_colors.get(ev["Subject"], "pill-violet")
                        done_style = "opacity:0.45;" if ev["Completed"] else ""
                        strike = "text-decoration:line-through;color:#6e7681;" if ev["Completed"] else ""
                        border_color = '#ef4444' if int(ev['Priority'])==1 else ('#f59e0b' if int(ev['Priority'])==2 else '#22c55e')

                        # HTML-escape all user-supplied strings to prevent <div> injection
                        safe_subject = _html.escape(str(ev["Subject"]))
                        safe_topic = _html.escape(str(ev["Topic"]))
                        raw_note = re.sub(r"<[^>]*>", "", str(ev["Note"])).strip() if ev.get("Note") else ""
                        safe_note = _html.escape(raw_note)
                        note_html = f'<div style="font-size:0.68rem;color:#6e7681;margin-top:3px;font-style:italic;">{safe_note}</div>' if safe_note else ""

                        # Render card HTML
                        st.markdown(f"""
                        <div class="kanban-card" style="{done_style}border-left:3px solid {border_color};">
                          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px;">
                            <div style="flex:1;">
                              <span class="pill {subj_cls}">{safe_subject}</span>
                              <div class="card-topic" style="margin-top:5px;{strike}">{safe_topic}</div>
                              <div class="card-meta">
                                <span>⏱️ {ev['Hours']:.1f}h</span>
                                <span class="priority-chip {p_cls}">{p_lbl}</span>
                              </div>
                              {note_html}
                            </div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)

                        # Interactive controls below card
                        ctrl1, ctrl2 = st.columns([3, 1])
                        with ctrl1:
                            new_checked = st.checkbox(
                                "✅ Done" if not ev["Completed"] else "✓ Completed",
                                value=bool(ev["Completed"]),
                                key=f"plan_done_{ev['ID']}"
                            )
                            if new_checked != bool(ev["Completed"]):
                                ev_id = int(ev["ID"])
                                set_planner_event_completion(ev_id, new_checked)
                                if new_checked:
                                    # Auto-create daily log entry if not already present
                                    if get_log_by_event_id(ev_id) is None:
                                        add_daily_log_from_event(
                                            ev_id, ev["Date"],
                                            str(ev["Subject"]), str(ev["Topic"]),
                                            float(ev["Hours"])
                                        )
                                else:
                                    # Undo: remove the auto-created log
                                    delete_log_by_event_id(ev_id)
                                st.rerun()
                        with ctrl2:
                            if st.button("🗑️", key=f"plan_del_{ev['ID']}", help="Delete session"):
                                delete_planner_event(int(ev["ID"]))
                                st.rerun()


    # ── Week Summary (8th slot in the board) ──
    with cols_row2[3]:
        with st.container(border=True):
            st.markdown("""
            <div class="kanban-column-header">
              <div class="kanban-col-day">📊 Week Stats</div>
              <div class="kanban-col-date">Summary</div>
            </div>
            """, unsafe_allow_html=True)
            if not ev_df.empty:
                # Hours by subject
                subj_hours_week = ev_df.groupby("Subject")["Hours"].sum().sort_values(ascending=False)
                for s, h in subj_hours_week.items():
                    cls = subject_pill_colors.get(s, "pill-violet")
                    st.markdown(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 0;border-bottom:1px solid var(--border,#1c2333);"><span class="pill {cls}">{s}</span><span style="color:#c9d1d9;font-size:0.8rem;font-weight:600;">{h:.1f}h</span></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div style="color:#6e7681;font-size:0.78rem;text-align:center;padding:8px 0;">Add sessions to see stats</div>', unsafe_allow_html=True)

    # ── Planned vs Actual Chart ──
    if not ev_df.empty:
        st.markdown("---")
        st.markdown('<div class="section-title">📊 Planned vs Actual Hours (by Day)</div>', unsafe_allow_html=True)

        # Build per-day planned
        all_logs_raw = get_all_daily_logs()
        log_df2 = pd.DataFrame()
        if all_logs_raw:
            log_df2 = logs_to_df(all_logs_raw)
            # Convert to date for day-level groupby
            log_df2["_date"] = log_df2["Date"].dt.date

        planned_per_day = ev_df.groupby("Date")["Hours"].sum().reset_index()
        planned_per_day.columns = ["Date", "Planned"]
        planned_per_day["Date"] = pd.to_datetime(planned_per_day["Date"])

        if not log_df2.empty:
            actual_per_day = log_df2[
                (log_df2["_date"] >= week_monday) & (log_df2["_date"] <= week_sunday)
            ].groupby("_date")["Hours"].sum().reset_index()
            actual_per_day.columns = ["Date", "Actual"]
            actual_per_day["Date"] = pd.to_datetime(actual_per_day["Date"])
            merged = pd.merge(planned_per_day, actual_per_day, on="Date", how="outer").fillna(0)
        else:
            merged = planned_per_day.copy()
            merged["Actual"] = 0

        fig_pva = go.Figure()
        fig_pva.add_trace(go.Bar(x=merged["Date"], y=merged["Planned"], name="Planned",
                                  marker_color="#7c3aed", opacity=0.7))
        if "Actual" in merged.columns:
            fig_pva.add_trace(go.Bar(x=merged["Date"], y=merged["Actual"], name="Actual",
                                      marker_color="#06b6d4", opacity=0.9))
        fig_pva.update_layout(barmode="group")
        dark_layout(fig_pva, height=280)
        st.plotly_chart(fig_pva, use_container_width=True, config={"displayModeBar": False})


# ─────────────────────────────────────────────
#  PAGE: STUDY SCHEDULE (AI-powered)
# ─────────────────────────────────────────────
elif page_clean == "Study Schedule":
    st.title("📅 AI-Powered Study Schedule")
    st.caption("Generate a personalized weekly plan using Ollama + Llama3 based on your weak areas.")

    scheduler = StudyScheduler()
    logs = get_all_daily_logs()

    if not logs:
        st.warning("⚠️ Add some study entries first to generate a personalized schedule!")
    else:
        df = logs_to_df(logs)
        weak_subjects_dict = dict(df.groupby("Subject")["Accuracy"].mean())

        # Weak areas display
        st.markdown('<div class="section-title">📊 Your Weak Areas (input for schedule)</div>', unsafe_allow_html=True)
        wa_cols = st.columns(min(4, len(weak_subjects_dict)))
        for i, (subj, acc) in enumerate(sorted(weak_subjects_dict.items(), key=lambda x: x[1])[:4]):
            status = "🔴" if acc < 60 else ("🟡" if acc < 75 else "🟢")
            wa_cols[i].metric(f"{status} {subj}", f"{acc:.1f}%")

        st.markdown("---")

        connected, msg = scheduler.check_connection()

        if connected:
            st.success(f"✅ {msg}")
            if st.button("🤖 Generate Weekly Schedule", type="primary", use_container_width=True):
                with st.spinner("Generating personalized schedule with AI..."):
                    schedule_list, strategy = scheduler.generate_weekly_schedule(weak_subjects_dict)

                    if schedule_list:
                        st.success("✅ Schedule generated!")
                        if strategy:
                            st.info(f"📌 Strategy: {strategy}")

                        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                        schedule_by_day = {item.get("day"): item.get("sessions", []) for item in schedule_list if item.get("day")}

                        week_start = datetime.now().strftime("%Y-W%U")
                        clear_schedule(week_start)

                        cols = st.columns(4)
                        for idx, day in enumerate(days_order):
                            with cols[idx % 4]:
                                with st.container(border=True):
                                    if day in schedule_by_day:
                                        sessions = schedule_by_day[day]
                                        total_h = sum(s.get("hours", 0) for s in sessions)
                                        st.markdown(f"### {day}")
                                        st.caption(f"{total_h:.1f}h planned")
                                        for s in sessions:
                                            prio = s.get("priority", 2)
                                            p_cls = "p-high" if prio == 1 else ("p-medium" if prio == 2 else "p-low")
                                            st.markdown(f"""
                                            <div class="kanban-card" style="border-left:3px solid {'#ef4444' if prio==1 else ('#f59e0b' if prio==2 else '#22c55e')};">
                                              <div style="font-size:0.7rem;color:#8b949e;">{s.get('time','')}</div>
                                              <div style="font-size:0.85rem;font-weight:600;color:#f0f6fc;margin:3px 0;">{s.get('subject','')}</div>
                                              <div style="font-size:0.75rem;color:#c9d1d9;">{s.get('topic','')}</div>
                                              <div style="font-size:0.68rem;color:#6e7681;margin-top:4px;font-style:italic;">{s.get('reason','')}</div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                            add_schedule(week_start, day, s.get("subject",""), s.get("hours",0), prio, s.get("reason",""))
                                    else:
                                        st.markdown(f"### {day}")
                                        st.caption("Rest / Light review day")
                    else:
                        st.error(f"❌ Failed: {strategy}")

            st.markdown("---")
            weak_areas = [s for s, a in weak_subjects_dict.items() if a < 75]
            if weak_areas and st.button("💡 Get Today's Study Tips"):
                with st.spinner("Generating tips..."):
                    tips = scheduler.generate_daily_tips(weak_areas, 5.0)
                    st.info(tips)
        else:
            st.error(f"❌ {msg}")
            st.markdown("""
            **To enable AI schedule generation:**
            ```bash
            # Install Ollama
            ollama serve
            ollama pull llama3:8b-instruct-q4_K_M
            ```
            """)


# ─────────────────────────────────────────────
#  PAGE: NOTES & RESOURCES
# ─────────────────────────────────────────────
elif page_clean == "Notes & Resources":
    st.title("💾 Notes & Resources")

    tab1, tab2 = st.tabs(["✏️ Add / Edit Notes", "📚 Browse Notes"])

    with tab1:
        st.markdown('<div class="section-title">➕ Create Note</div>', unsafe_allow_html=True)

        if "youtube_links" not in st.session_state:
            st.session_state.youtube_links = [""]
        if "resource_links" not in st.session_state:
            st.session_state.resource_links = [""]

        c1, c2 = st.columns(2)
        with c1:
            note_subject = st.selectbox("Subject", SUBJECTS, key="note_subject")
            note_topic = st.text_input("Topic", placeholder="e.g., Deadlock, Hashing, etc.")
        with c2:
            note_text = st.text_area("Notes", placeholder="Write your notes, key formulas, tricks...", height=160)

        st.markdown('<div class="section-title">🎥 YouTube Links</div>', unsafe_allow_html=True)
        for i in range(len(st.session_state.youtube_links)):
            yc1, yc2 = st.columns([0.95, 0.05])
            with yc1:
                st.session_state.youtube_links[i] = st.text_input(
                    f"YouTube Link {i+1}", value=st.session_state.youtube_links[i],
                    placeholder="https://youtube.com/...", key=f"yt_{i}")
            with yc2:
                if st.button("🗑️", key=f"yt_del_{i}"):
                    st.session_state.youtube_links.pop(i)
                    st.rerun()
        if st.button("➕ Add YouTube Link"):
            st.session_state.youtube_links.append("")
            st.rerun()

        st.markdown('<div class="section-title">🔗 Resource Links</div>', unsafe_allow_html=True)
        for i in range(len(st.session_state.resource_links)):
            rc1, rc2 = st.columns([0.95, 0.05])
            with rc1:
                st.session_state.resource_links[i] = st.text_input(
                    f"Resource Link {i+1}", value=st.session_state.resource_links[i],
                    placeholder="https://...", key=f"res_{i}")
            with rc2:
                if st.button("🗑️", key=f"res_del_{i}"):
                    st.session_state.resource_links.pop(i)
                    st.rerun()
        if st.button("➕ Add Resource Link"):
            st.session_state.resource_links.append("")
            st.rerun()

        st.markdown("")
        if st.button("💾 Save Notes", type="primary", use_container_width=True):
            if note_subject and note_topic.strip() and note_text.strip():
                yt_clean = [l for l in st.session_state.youtube_links if l.strip()]
                res_clean = [l for l in st.session_state.resource_links if l.strip()]
                add_note(note_subject, note_topic.strip(), note_text.strip(), yt_clean, res_clean)
                st.session_state.youtube_links = [""]
                st.session_state.resource_links = [""]
                st.success("✅ Notes saved!")
                st.rerun()
            else:
                st.error("❌ Please fill in Subject, Topic, and Notes.")

    with tab2:
        st.markdown('<div class="section-title">📚 Browse All Notes</div>', unsafe_allow_html=True)
        subj_filter = st.selectbox("Filter by Subject", ["All"] + SUBJECTS, key="note_filter")
        all_notes = get_all_notes(None if subj_filter == "All" else subj_filter)

        if all_notes:
            search_q = st.text_input("🔍 Search notes", placeholder="Search by topic or content...")
            if search_q:
                all_notes = [n for n in all_notes if
                             search_q.lower() in n["topic"].lower() or
                             search_q.lower() in n["notes"].lower()]

            st.caption(f"{len(all_notes)} note(s) found")
            for note in all_notes:
                with st.container(border=True):
                    nc1, nc2, nc3 = st.columns([3, 2, 1])
                    with nc1:
                        _pill_color = SUBJECT_COLORS.get(note['subject'], "#7c3aed")
                        st.markdown(
                            f'<span style="background:{_pill_color}22;color:{_pill_color};border:1px solid {_pill_color}44;'
                            f'border-radius:6px;padding:2px 10px;font-size:0.73rem;font-weight:600;'
                            f'display:inline-block;margin-right:6px;">{note["subject"]}</span>'
                            f'<strong style="color:#f0f6fc;">{note["topic"]}</strong>',
                            unsafe_allow_html=True
                        )
                    with nc3:
                        st.caption(f"Updated: {note['updated_date'][:10]}")

                    st.markdown(f'<div style="color:#c9d1d9;font-size:0.875rem;margin:8px 0;white-space:pre-wrap;">{note["notes"]}</div>', unsafe_allow_html=True)

                    yt_links = note.get("youtube_link", [])
                    res_links = note.get("resource_link", [])
                    if yt_links or res_links:
                        lc1, lc2 = st.columns(2)
                        if yt_links:
                            with lc1:
                                for l in yt_links:
                                    if l:
                                        st.markdown(f"🎥 [Watch Video]({l})")
                        if res_links:
                            with lc2:
                                for l in res_links:
                                    if l:
                                        st.markdown(f"🔗 [Open Resource]({l})")

                    if st.button("🗑️ Delete Note", key=f"del_note_{note['id']}"):
                        delete_note(note['subject'], note['topic'])
                        st.success("Note deleted.")
                        st.rerun()
        else:
            st.info("No notes found. Create one in the 'Add / Edit Notes' tab!")


# ─────────────────────────────────────────────
#  PAGE: ADVANCED REPORTS
# ─────────────────────────────────────────────
elif page_clean in ("Advanced Reports", "Reports & Weak Areas"):
    st.title("📊 Advanced Reports")

    report_gen = ReportGenerator()
    logs = get_all_daily_logs()
    tests = get_all_mock_tests()

    if not logs:
        st.warning("⚠️ No study data yet. Add entries to generate reports!")
    else:
        df_logs = logs_to_df(logs)
        df_logs["Date"] = pd.to_datetime(df_logs["Date"])

        df_tests = pd.DataFrame()
        if tests:
            df_tests = pd.DataFrame(tests, columns=["ID", "Date", "Score", "Accuracy", "Time (min)", "Weak Subjects", "Silly Mistakes"])
            df_tests["Date"] = pd.to_datetime(df_tests["Date"])

        tab1, tab2, tab3 = st.tabs(["📈 Monthly Report", "📋 Progress Summary", "📉 Trends"])

        with tab1:
            st.markdown('<div class="section-title">📆 Monthly Performance</div>', unsafe_allow_html=True)
            rc1, rc2 = st.columns(2)
            with rc1:
                month = st.number_input("Month", min_value=1, max_value=12, value=datetime.now().month)
            with rc2:
                year = st.number_input("Year", min_value=2020, max_value=2030, value=datetime.now().year)

            if st.button("📊 Generate Report", type="primary"):
                report = report_gen.generate_monthly_report(df_logs, month, year)
                if "error" in report:
                    st.warning(f"⚠️ {report['error']}")
                else:
                    st.success(f"✅ Report for {report['period']}")
                    summary = report["summary"]
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Total Hours", f"{summary['total_hours']:.1f}h")
                    m2.metric("Total PYQs", summary["total_pyqs"])
                    m3.metric("Avg Accuracy", f"{summary['avg_accuracy']:.1f}%")
                    m4.metric("Study Days", summary["study_days"])

                    st.markdown("---")
                    st.markdown('<div class="section-title">📚 Subject Performance</div>', unsafe_allow_html=True)
                    subj_d = report["subject_wise"]
                    subj_df = pd.DataFrame([
                        {"Subject": k, "Hours": v["Hours"], "Accuracy": f"{v['Accuracy']:.1f}%",
                         "PYQs": v["Attempted"], "Status": v["Status"]}
                        for k, v in subj_d.items()
                    ])
                    render_html_table(subj_df)

                    st.markdown("---")
                    st.markdown('<div class="section-title">📈 Trends</div>', unsafe_allow_html=True)
                    trends = report["trends"]
                    t1, t2, t3 = st.columns(3)
                    t1.metric("Start Accuracy", f"{trends['start_accuracy']:.1f}%")
                    t2.metric("End Accuracy", f"{trends['end_accuracy']:.1f}%")
                    t3.metric("Improvement", f"{trends['improvement']:+.1f}%")

                    st.markdown("---")
                    st.markdown('<div class="section-title">🎯 Recommendations</div>', unsafe_allow_html=True)
                    for i, rec in enumerate(report["recommendations"], 1):
                        st.info(f"{i}. {rec}")

        with tab2:
            st.markdown('<div class="section-title">📋 Full Progress Summary</div>', unsafe_allow_html=True)
            summary_text = report_gen.generate_progress_summary(df_logs, df_tests)
            st.code(summary_text, language=None)
            st.download_button("📥 Export Summary", summary_text,
                                f"progress_summary_{datetime.now().strftime('%Y%m%d')}.txt", "text/plain")

        with tab3:
            st.markdown('<div class="section-title">📉 Performance Trends</div>', unsafe_allow_html=True)
            daily_acc = df_logs.groupby("Date")["Accuracy"].mean().reset_index()
            fig_acc = px.line(daily_acc, x="Date", y="Accuracy", markers=True, color_discrete_sequence=["#7c3aed"])
            fig_acc.add_hline(y=75, line_dash="dot", line_color="rgba(34,197,94,0.5)", annotation_text="75% target")
            dark_layout(fig_acc, height=280)
            fig_acc.update_traces(line=dict(width=2.5))
            st.plotly_chart(fig_acc, use_container_width=True, config={"displayModeBar": False})

            daily_h = df_logs.groupby("Date")["Hours"].sum().reset_index()
            fig_h = px.bar(daily_h, x="Date", y="Hours",
                            color="Hours", color_continuous_scale=["#1c2333", "#7c3aed", "#22c55e"])
            fig_h.add_hline(y=DAILY_GOAL_HOURS, line_dash="dot", line_color="rgba(34,197,94,0.5)",
                             annotation_text=f"{DAILY_GOAL_HOURS:.0f}h goal")
            dark_layout(fig_h, height=280)
            st.plotly_chart(fig_h, use_container_width=True, config={"displayModeBar": False})

    if page_clean == "Reports & Weak Areas":
        st.markdown("---")
        st.markdown('<div class="section-title">🔍 Weak Area Analyzer</div>', unsafe_allow_html=True)
        report_logs = get_all_daily_logs()
        if report_logs:
            report_df = logs_to_df(report_logs)
            weak_summary = report_df[report_df["Attempted"] > 0].groupby(["Subject", "Topic"], as_index=False).agg(
                Accuracy=("Accuracy", "mean"), PYQs=("Attempted", "sum"), Hours=("Hours", "sum")
            ).sort_values("Accuracy")
            weak_summary = weak_summary[weak_summary["Accuracy"] < 60].round(1)
            if weak_summary.empty:
                st.success("🎉 No weak topics below 60% accuracy.")
            else:
                weak_summary["Status"] = weak_summary["Accuracy"].apply(
                    lambda value: "🔴 Critical" if value < 40 else "🟠 Weak"
                )
                render_html_table(weak_summary)
        else:
            st.info("Add study sessions to analyze weak areas.")


# ─────────────────────────────────────────────
#  PAGE: WEAK AREA ANALYZER
# ─────────────────────────────────────────────
elif page_clean == "Weak Area Analyzer":
    st.title("🔍 Weak Area Analyzer")

    logs = get_all_daily_logs()
    if not logs:
        st.info("No data yet. Add study entries to analyze your weak areas.")
    else:
        df = logs_to_df(logs)

        total_sessions = len(df)
        pyq_sessions = df[df["Attempted"] > 0]
        no_pyq_sessions = df[df["Attempted"] == 0]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Hours", f"{df['Hours'].sum():.1f}h")
        m2.metric("Total PYQs", int(df["Attempted"].sum()))
        m3.metric("Overall Accuracy", f"{pyq_sessions['Accuracy'].mean():.1f}%" if not pyq_sessions.empty else "N/A")
        m4.metric("Sessions", f"{total_sessions} ({len(pyq_sessions)} with PYQs)")

        # Explain the filter clearly
        if not no_pyq_sessions.empty:
            st.info(
                f"ℹ️ **{len(no_pyq_sessions)} session(s)** had no PYQs attempted and are excluded from accuracy analysis. "
                f"Only sessions where you attempted PYQs ({len(pyq_sessions)} sessions) count towards weak/strong areas."
            )

        if pyq_sessions.empty:
            st.warning("No sessions with PYQs yet. Start attempting PYQs in your study sessions to see weak areas!")
        else:
            st.markdown("---")

            # Use only sessions with PYQs for accuracy-based analysis
            df_acc = pyq_sessions.copy()

            # Weak topics
            weak_topics = df_acc[df_acc["Accuracy"] < 60].sort_values("Accuracy")
            avg_topics = df_acc[(df_acc["Accuracy"] >= 60) & (df_acc["Accuracy"] < 75)].sort_values("Accuracy")
            strong_topics = df_acc[df_acc["Accuracy"] >= 75]

            c1, c2, c3 = st.columns(3)
            c1.metric("🔴 Weak Topics (<60%)", len(weak_topics["Topic"].unique()) if not weak_topics.empty else 0)
            c2.metric("🟡 Average Topics (60-75%)", len(avg_topics["Topic"].unique()) if not avg_topics.empty else 0)
            c3.metric("🟢 Strong Topics (≥75%)", len(strong_topics["Topic"].unique()) if not strong_topics.empty else 0)

            st.markdown("---")

            if not weak_topics.empty:
                st.markdown('<div class="section-title">🔴 Weak Topics — Focus Immediately</div>', unsafe_allow_html=True)
                weak_display = weak_topics.groupby(["Subject", "Topic"]).agg(
                    Accuracy=("Accuracy", "mean"), PYQs=("Attempted", "sum"), Hours=("Hours", "sum")
                ).reset_index().sort_values("Accuracy")
                weak_display["Accuracy"] = weak_display["Accuracy"].round(1)
                weak_display["Status"] = weak_display["Accuracy"].apply(lambda x: "🔴 Critical" if x < 40 else "🟠 Weak")

                fig_weak = px.bar(weak_display.head(10), x="Accuracy", y="Topic", orientation="h",
                                   color="Subject", color_discrete_sequence=CHART_COLORS)
                fig_weak.add_vline(x=60, line_dash="dot", line_color="rgba(245,158,11,0.6)",
                                    annotation_text="60% threshold", annotation_font_color="#f59e0b")
                dark_layout(fig_weak, height=min(300, len(weak_display) * 35 + 60))
                st.plotly_chart(fig_weak, use_container_width=True, config={"displayModeBar": False})

                st.dataframe(weak_display, use_container_width=True, hide_index=True)

                # Subject-level weak analysis
                st.markdown("---")
                st.markdown('<div class="section-title">📋 Subject-level Analysis</div>', unsafe_allow_html=True)
                weak_by_subj = weak_topics.groupby("Subject").agg(
                    Accuracy=("Accuracy", "mean"), WeakTopics=("Topic", "nunique")
                ).reset_index().sort_values("Accuracy")
                weak_by_subj["Accuracy"] = weak_by_subj["Accuracy"].round(1)
                weak_by_subj["Priority"] = weak_by_subj["Accuracy"].apply(
                    lambda x: "🔴 Critical" if x < 40 else "🟠 Weak")

                for _, row in weak_by_subj.iterrows():
                    st.warning(f"**{row['Subject']}**: {row['Accuracy']:.1f}% avg · {int(row['WeakTopics'])} weak topic(s) · {row['Priority']}")
            else:
                st.success("🎉 No weak topics! All PYQ sessions above 60% accuracy. Keep it up!")

            # Show study-only topics separately
            if not no_pyq_sessions.empty:
                st.markdown("---")
                st.markdown('<div class="section-title">📚 Study-only Sessions (No PYQs attempted)</div>', unsafe_allow_html=True)
                st.caption("These sessions are excluded from weak area analysis since no questions were attempted.")
                study_only = no_pyq_sessions.groupby(["Subject", "Topic"]).agg(
                    Sessions=("ID", "count"), Hours=("Hours", "sum")
                ).reset_index().sort_values("Hours", ascending=False)
                st.dataframe(study_only, use_container_width=True, hide_index=True)

        st.markdown("---")

        # Export
        exp_c1, exp_c2 = st.columns(2)
        with exp_c1:
            export_df = df.copy()
            export_df["Date"] = export_df["Date"].astype(str)
            export_df["Status"] = export_df["Accuracy"].apply(lambda x: "Strong" if x >= 75 else ("Average" if x >= 60 else "Weak"))
            st.download_button("📥 Export Full Logs", export_df.to_csv(index=False), "daily_logs.csv", "text/csv")
        with exp_c2:
            summary_txt = f"Total Study: {df['Hours'].sum():.1f}h | PYQs: {int(df['Attempted'].sum())} | Accuracy: {df['Accuracy'].mean():.1f}%"
            st.download_button("📋 Export Summary", summary_txt, "summary.txt", "text/plain")


# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<div class="footer">🎯 GATE CSE Tracker · Built for serious preparation · Stay consistent, stay focused 💪</div>',
    unsafe_allow_html=True
)
