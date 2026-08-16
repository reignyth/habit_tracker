"""Unit tests for functional-style habit analytics."""

from typing import List

import pytest

from analytics import (
    calculate_streak,
    get_all_habits,
    get_habits_by_periodicity,
    get_longest_streak_all,
    get_longest_streak_for,
)
from habit import Habit


def make_habit(name: str, periodicity: str, completions: List[str]) -> Habit:
    """Create a habit with fixed test data."""
    return Habit(
        name=name,
        periodicity=periodicity,
        created_at="2026-04-06T09:00:00",
        completions=completions,
    )


def test_get_all_habits_returns_copy():
    """Test that get_all_habits returns a copy of the habit list."""
    habit = make_habit("10k Steps", "daily", [])
    habits = [habit]

    result = get_all_habits(habits)
    result.clear()

    assert result == []
    assert habits == [habit]


def test_get_habits_by_periodicity_returns_daily_habits():
    """Test that daily habits can be filtered by periodicity."""
    daily = make_habit("10k Steps", "daily", [])
    weekly = make_habit("Weekly Reset", "weekly", [])

    result = get_habits_by_periodicity([daily, weekly], "daily")

    assert result == [daily]


def test_get_habits_by_periodicity_returns_weekly_habits():
    """Test that weekly habits can be filtered by periodicity."""
    daily = make_habit("Focus Time", "daily", [])
    weekly = make_habit("Screen-Free Day", "weekly", [])

    result = get_habits_by_periodicity([daily, weekly], "weekly")

    assert result == [weekly]


def test_get_habits_by_periodicity_normalizes_input():
    """Test that periodicity input is cleaned and normalized."""
    daily = make_habit("Language Practice", "daily", [])

    result = get_habits_by_periodicity([daily], " DAILY ")

    assert result == [daily]


def test_get_habits_by_periodicity_rejects_invalid_periodicity():
    """Test that invalid periodicity values are rejected."""
    habit = make_habit("10k Steps", "daily", [])

    with pytest.raises(ValueError, match="Periodicity"):
        get_habits_by_periodicity([habit], "monthly")


def test_daily_streak_counts_consecutive_days():
    """Test that daily streaks count consecutive calendar dates."""
    habit = make_habit(
        "10k Steps",
        "daily",
        [
            "2026-04-06T09:00:00",
            "2026-04-07T09:00:00",
            "2026-04-08T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 3


def test_daily_streak_breaks_after_missed_day():
    """Test that a missed daily period breaks the streak."""
    habit = make_habit(
        "Focus Time",
        "daily",
        [
            "2026-04-06T09:00:00",
            "2026-04-07T09:00:00",
            "2026-04-09T09:00:00",
            "2026-04-10T09:00:00",
            "2026-04-11T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 3


def test_daily_streak_ignores_duplicate_completions_on_same_day():
    """Test that multiple completions on the same day count as one period."""
    habit = make_habit(
        "Language Practice",
        "daily",
        [
            "2026-04-06T09:00:00",
            "2026-04-06T18:00:00",
            "2026-04-07T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 2


def test_daily_streak_works_with_unsorted_completions():
    """Test that daily streaks work even when completions are unsorted."""
    habit = make_habit(
        "10k Steps",
        "daily",
        [
            "2026-04-08T09:00:00",
            "2026-04-06T09:00:00",
            "2026-04-07T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 3


def test_weekly_streak_counts_consecutive_iso_weeks():
    """Test that weekly streaks count consecutive ISO calendar weeks."""
    habit = make_habit(
        "Weekly Reset",
        "weekly",
        [
            "2026-04-06T09:00:00",
            "2026-04-13T09:00:00",
            "2026-04-20T09:00:00",
            "2026-04-27T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 4


def test_weekly_streak_breaks_after_missed_week():
    """Test that a missed weekly period breaks the streak."""
    habit = make_habit(
        "Screen-Free Day",
        "weekly",
        [
            "2026-04-06T09:00:00",
            "2026-04-13T09:00:00",
            "2026-04-27T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 2


def test_weekly_streak_uses_same_iso_week_as_one_period():
    """Test that multiple completions in one ISO week count as one period."""
    habit = make_habit(
        "Weekly Reset",
        "weekly",
        [
            "2026-04-06T09:00:00",
            "2026-04-08T18:00:00",
            "2026-04-13T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 2


def test_weekly_streak_works_with_unsorted_completions():
    """Test that weekly streaks work even when completions are unsorted."""
    habit = make_habit(
        "Weekly Reset",
        "weekly",
        [
            "2026-04-20T09:00:00",
            "2026-04-06T09:00:00",
            "2026-04-13T09:00:00",
        ],
    )

    assert calculate_streak(habit) == 3


def test_empty_completion_list_has_zero_streak():
    """Test that a habit without completions has a zero streak."""
    habit = make_habit("Focus Time", "daily", [])

    assert calculate_streak(habit) == 0


def test_get_longest_streak_for_returns_selected_habit_streak():
    """Test that get_longest_streak_for returns one habit's longest streak."""
    habit = make_habit(
        "10k Steps",
        "daily",
        [
            "2026-04-06T09:00:00",
            "2026-04-07T09:00:00",
        ],
    )

    assert get_longest_streak_for(habit) == 2


def test_get_longest_streak_all_returns_highest_streak():
    """Test that get_longest_streak_all returns the highest streak value."""
    habit_one = make_habit(
        "10k Steps",
        "daily",
        [
            "2026-04-06T09:00:00",
            "2026-04-07T09:00:00",
        ],
    )
    habit_two = make_habit(
        "Weekly Reset",
        "weekly",
        [
            "2026-04-06T09:00:00",
            "2026-04-13T09:00:00",
            "2026-04-20T09:00:00",
        ],
    )

    assert get_longest_streak_all([habit_one, habit_two]) == 3


def test_get_longest_streak_all_returns_zero_for_empty_list():
    """Test that get_longest_streak_all returns zero when no habits exist."""
    assert get_longest_streak_all([]) == 0


def test_calculate_streak_rejects_invalid_completion_timestamp():
    """Test that analytics rejects invalid completion timestamps."""
    habit = make_habit("Focus Time", "daily", [])
    habit.completions = ["bad-timestamp"]

    with pytest.raises(ValueError, match="Completion timestamp"):
        calculate_streak(habit)


def test_calculate_streak_rejects_invalid_habit_periodicity():
    """Test that analytics rejects invalid habit periodicity values."""
    habit = make_habit("Focus Time", "daily", ["2026-04-06T09:00:00"])
    habit.periodicity = "monthly"

    with pytest.raises(ValueError, match="Periodicity"):
        calculate_streak(habit)
