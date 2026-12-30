"""Pure helpers for study-progress metrics."""

from datetime import date, datetime, timedelta
from typing import Iterable, Optional, Union


def calculate_streak(
    study_dates: Iterable[Union[date, datetime, str]],
    today: Optional[date] = None,
) -> int:
    """Count consecutive study days, keeping yesterday's streak alive until today ends."""
    normalized_dates = set()
    for study_date in study_dates:
        if isinstance(study_date, datetime):
            normalized_dates.add(study_date.date())
        elif isinstance(study_date, date):
            normalized_dates.add(study_date)
        else:
            normalized_dates.add(date.fromisoformat(str(study_date)[:10]))

    current_day = today or date.today()
    streak_day = current_day if current_day in normalized_dates else current_day - timedelta(days=1)
    if streak_day not in normalized_dates:
        return 0

    streak = 0
    while streak_day in normalized_dates:
        streak += 1
        streak_day -= timedelta(days=1)
    return streak
