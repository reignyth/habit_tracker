"""Create predefined example habits for the habit tracker."""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, List, Union

from habit import Habit
from storage import DEFAULT_FILE, save_habits


START_DATE = datetime(2026, 4, 6, 9, 0, 0)
TRACKING_DAYS = 28
TRACKING_WEEKS = 4


def build_predefined_habits() -> List[Habit]:
    """
    Build the five predefined example habits.

    Returns:
        list[Habit]: Predefined Habit objects with completion timestamps.
    """
    daily_dates = [
        START_DATE + timedelta(days=offset) for offset in range(TRACKING_DAYS)
    ]

    weekly_dates = [
        START_DATE + timedelta(weeks=offset) for offset in range(TRACKING_WEEKS)
    ]

    return [
        Habit(
            "10k Steps",
            "daily",
            created_at=START_DATE.isoformat(timespec="seconds"),
            completions=_to_timestamps(daily_dates),
        ),
        Habit(
            "Focus Time",
            "daily",
            created_at=START_DATE.isoformat(timespec="seconds"),
            completions=_to_timestamps(
                date_value
                for index, date_value in enumerate(daily_dates)
                if index != 10
            ),
        ),
        Habit(
            "Language Practice",
            "daily",
            created_at=START_DATE.isoformat(timespec="seconds"),
            completions=_to_timestamps(
                date_value
                for index, date_value in enumerate(daily_dates)
                if index not in (7, 15)
            ),
        ),
        Habit(
            "Weekly Reset",
            "weekly",
            created_at=START_DATE.isoformat(timespec="seconds"),
            completions=_to_timestamps(weekly_dates),
        ),
        Habit(
            "Screen-Free Day",
            "weekly",
            created_at=START_DATE.isoformat(timespec="seconds"),
            completions=_to_timestamps(
                date_value
                for index, date_value in enumerate(weekly_dates)
                if index != 2
            ),
        ),
    ]


def load_predefined_habits(
    file_path: Union[str, Path] = DEFAULT_FILE,
) -> List[Habit]:
    """
    Create predefined habits, save them to JSON storage, and return them.

    Args:
        file_path (str | Path, optional): Path to the JSON storage file.

    Returns:
        list[Habit]: Predefined Habit objects saved to storage.
    """
    habits = build_predefined_habits()
    save_habits(habits, file_path)
    return habits


def _to_timestamps(date_values: Iterable[datetime]) -> List[str]:
    """Convert datetimes to ISO timestamp strings."""
    return [date_value.isoformat(timespec="seconds") for date_value in date_values]
