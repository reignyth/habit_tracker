"""Provide functional-style analytics for tracked habit data."""

from datetime import date, datetime, timedelta
from typing import List, Sequence

from habit import Habit


VALID_PERIODS = Habit.VALID_PERIODICITIES


def get_all_habits(habits: Sequence[Habit]) -> List[Habit]:
    """
    Return all currently tracked habits as a new list.

    Args:
        habits (Sequence[Habit]): Habit objects to analyze.

    Returns:
        list[Habit]: A copy of the tracked habits.
    """
    return list(habits)


def get_habits_by_periodicity(
    habits: Sequence[Habit],
    periodicity: str,
) -> List[Habit]:
    """
    Return all habits that match the requested periodicity.

    Args:
        habits (Sequence[Habit]): Habit objects to filter.
        periodicity (str): Habit period. Must be "daily" or "weekly".

    Returns:
        list[Habit]: Habits with the requested periodicity.

    Raises:
        ValueError: If the periodicity is invalid.
    """
    periodicity = _validate_periodicity(periodicity)
    return list(filter(lambda habit: habit.periodicity == periodicity, habits))


def get_longest_streak_all(habits: Sequence[Habit]) -> int:
    """
    Return the longest streak across all tracked habits.

    Args:
        habits (Sequence[Habit]): Habit objects to analyze.

    Returns:
        int: Longest streak length measured in completed habit periods.
    """
    return max(map(calculate_streak, habits), default=0)


def get_longest_streak_for(habit: Habit) -> int:
    """
    Return the longest streak for one selected habit.

    Args:
        habit (Habit): Habit object to analyze.

    Returns:
        int: Longest streak length measured in completed habit periods.
    """
    return calculate_streak(habit)


def calculate_streak(habit: Habit) -> int:
    """
    Calculate the longest streak for one habit.

    A streak is a sequence of consecutive completed periods.
    Daily habits are counted by unique calendar dates.
    Weekly habits are counted by unique ISO calendar weeks.

    Args:
        habit (Habit): Habit object to analyze.

    Returns:
        int: Longest streak length measured in completed habit periods.

    Raises:
        ValueError: If the habit periodicity is invalid.
        ValueError: If a completion timestamp is invalid.
    """
    periodicity = _validate_periodicity(habit.periodicity)

    if not habit.completions:
        return 0

    if periodicity == "daily":
        unique_periods = _get_unique_daily_dates(habit.completions)
        return _count_consecutive_dates(unique_periods, timedelta(days=1))

    unique_periods = _get_unique_week_starts(habit.completions)
    return _count_consecutive_dates(unique_periods, timedelta(weeks=1))


def _get_unique_daily_dates(completions: Sequence[str]) -> List[date]:
    """
    Return sorted unique completion dates for a daily habit.

    Args:
        completions (Sequence[str]): ISO-formatted completion timestamps.

    Returns:
        list[date]: Sorted unique calendar dates.

    Raises:
        ValueError: If a completion timestamp is invalid.
    """
    return sorted(set(map(_parse_completion_date, completions)))


def _get_unique_week_starts(completions: Sequence[str]) -> List[date]:
    """
    Return sorted unique ISO week start dates for a weekly habit.

    Args:
        completions (Sequence[str]): ISO-formatted completion timestamps.

    Returns:
        list[date]: Sorted Monday dates for completed ISO weeks.

    Raises:
        ValueError: If a completion timestamp is invalid.
    """
    return sorted(
        {
            _get_iso_week_start(_parse_completion_date(timestamp))
            for timestamp in completions
        }
    )


def _get_iso_week_start(date_value: date) -> date:
    """
    Return the Monday date of the ISO week containing the given date.

    Args:
        date_value (date): Calendar date.

    Returns:
        date: Monday date of the same ISO week.
    """
    return date_value - timedelta(days=date_value.isoweekday() - 1)


def _count_consecutive_dates(dates: Sequence[date], step: timedelta) -> int:
    """
    Return the longest consecutive run in sorted period dates.

    Args:
        dates (Sequence[date]): Sorted unique period dates.
        step (timedelta): Expected distance between consecutive periods.

    Returns:
        int: Longest consecutive run length.
    """
    if not dates:
        return 0

    longest = 1
    current = 1

    for previous, current_date in zip(dates, dates[1:]):
        if current_date - previous == step:
            current += 1
        else:
            current = 1

        if current > longest:
            longest = current

    return longest


def _parse_completion_date(timestamp: str) -> date:
    """
    Convert an ISO-formatted completion timestamp into a date.

    Args:
        timestamp (str): ISO-formatted completion timestamp.

    Returns:
        date: Calendar date extracted from the timestamp.

    Raises:
        ValueError: If the timestamp is invalid.
    """
    if not isinstance(timestamp, str):
        raise ValueError("Completion timestamp must be a valid ISO timestamp")

    try:
        return datetime.fromisoformat(timestamp).date()
    except ValueError as exc:
        raise ValueError("Completion timestamp must be a valid ISO timestamp") from exc


def _validate_periodicity(periodicity: str) -> str:
    """
    Validate and normalize one periodicity value.

    Args:
        periodicity (str): Periodicity value to validate.

    Returns:
        str: Normalized periodicity value.

    Raises:
        ValueError: If the periodicity is invalid.
    """
    if not isinstance(periodicity, str):
        raise ValueError("Periodicity must be 'daily' or 'weekly'")

    periodicity = periodicity.strip().lower()
    if periodicity not in VALID_PERIODS:
        raise ValueError("Periodicity must be 'daily' or 'weekly'")

    return periodicity
