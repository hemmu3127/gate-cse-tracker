from datetime import date, datetime, timedelta

from study_metrics import calculate_streak


def test_streak_counts_daily_logs_and_focus_sessions_together():
    today = date(2026, 10, 5)
    study_dates = [
        datetime(2026, 10, 5, 9, 30),
        "2026-10-04",
        date(2026, 10, 3),
    ]

    assert calculate_streak(study_dates, today=today) == 3


def test_streak_remains_until_the_end_of_a_new_day():
    today = date(2026, 10, 5)

    assert calculate_streak(["2026-10-04", "2026-10-03"], today=today) == 2


def test_streak_starts_over_after_a_missed_day():
    today = date(2026, 10, 5)
    study_dates = [today, today - timedelta(days=2)]

    assert calculate_streak(study_dates, today=today) == 1


def test_old_study_dates_do_not_keep_a_streak_alive():
    today = date(2026, 10, 5)

    assert calculate_streak(["2026-10-02"], today=today) == 0
