"""Unit tests for predefined habit fixture data."""

from datetime import datetime, timedelta

from analytics import get_longest_streak_all, get_longest_streak_for
from fixtures import (
    START_DATE,
    TRACKING_DAYS,
    TRACKING_WEEKS,
    build_predefined_habits,
    load_predefined_habits,
)
from habit import Habit
from storage import load_habits


EXPECTED_STREAKS = {
    "10k Steps": 28,
    "Focus Time": 17,
    "Language Practice": 12,
    "Weekly Reset": 4,
    "Screen-Free Day": 2,
}


def test_build_predefined_habits_creates_five_habits():
    """Test that exactly five predefined habits are created."""
    habits = build_predefined_habits()

    assert len(habits) == 5


def test_build_predefined_habits_returns_habit_objects():
    """Test that all predefined items are Habit objects."""
    habits = build_predefined_habits()

    assert all(isinstance(habit, Habit) for habit in habits)


def test_predefined_habit_names_are_correct():
    """Test that the predefined habits have the expected names."""
    habits = build_predefined_habits()
    names = [habit.name for habit in habits]

    assert names == [
        "10k Steps",
        "Focus Time",
        "Language Practice",
        "Weekly Reset",
        "Screen-Free Day",
    ]


def test_predefined_habits_include_daily_and_weekly_periodicities():
    """Test that predefined habits include both daily and weekly habits."""
    habits = build_predefined_habits()
    periodicities = [habit.periodicity for habit in habits]

    assert periodicities.count("daily") == 3
    assert periodicities.count("weekly") == 2


def test_predefined_habits_use_expected_creation_timestamp():
    """Test that all predefined habits use the expected creation timestamp."""
    habits = build_predefined_habits()
    expected_timestamp = START_DATE.isoformat(timespec="seconds")

    assert all(habit.created_at == expected_timestamp for habit in habits)


def test_daily_predefined_habits_have_expected_completion_counts():
    """Test that daily predefined habits contain the expected completion counts."""
    habits = build_predefined_habits()

    completions_by_name = {habit.name: len(habit.completions) for habit in habits}

    assert completions_by_name["10k Steps"] == TRACKING_DAYS
    assert completions_by_name["Focus Time"] == TRACKING_DAYS - 1
    assert completions_by_name["Language Practice"] == TRACKING_DAYS - 2


def test_weekly_predefined_habits_have_expected_completion_counts():
    """Test that weekly predefined habits contain the expected completion counts."""
    habits = build_predefined_habits()

    completions_by_name = {habit.name: len(habit.completions) for habit in habits}

    assert completions_by_name["Weekly Reset"] == TRACKING_WEEKS
    assert completions_by_name["Screen-Free Day"] == TRACKING_WEEKS - 1


def test_predefined_completion_timestamps_are_valid_iso_strings():
    """Test that all predefined completion timestamps are valid ISO strings."""
    habits = build_predefined_habits()

    for habit in habits:
        for timestamp in habit.completions:
            datetime.fromisoformat(timestamp)


def test_predefined_completion_timestamps_are_inside_expected_period():
    """Test that all predefined completions are inside the tracking period."""
    habits = build_predefined_habits()
    period_start = START_DATE
    period_end = START_DATE + timedelta(days=TRACKING_DAYS)

    for habit in habits:
        for timestamp in habit.completions:
            completion_time = datetime.fromisoformat(timestamp)
            assert period_start <= completion_time < period_end


def test_predefined_habit_streaks_are_expected():
    """Test that predefined habits produce the expected longest streaks."""
    habits = build_predefined_habits()

    streaks_by_name = {habit.name: get_longest_streak_for(habit) for habit in habits}

    assert streaks_by_name == EXPECTED_STREAKS


def test_predefined_habits_have_expected_overall_longest_streak():
    """Test that predefined habits produce the expected overall longest streak."""
    habits = build_predefined_habits()

    assert get_longest_streak_all(habits) == max(EXPECTED_STREAKS.values())


def test_load_predefined_habits_saves_habits_to_json(tmp_path):
    """Test that load_predefined_habits saves predefined habits to JSON storage."""
    file_path = tmp_path / "habits.json"

    returned_habits = load_predefined_habits(file_path)
    loaded_habits = load_habits(file_path)

    assert file_path.exists()
    assert [habit.to_dict() for habit in loaded_habits] == [
        habit.to_dict() for habit in returned_habits
    ]


def test_load_predefined_habits_returns_five_habits(tmp_path):
    """Test that load_predefined_habits returns the five predefined habits."""
    file_path = tmp_path / "habits.json"

    habits = load_predefined_habits(file_path)

    assert len(habits) == 5
