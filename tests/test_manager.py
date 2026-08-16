"""Unit tests for the HabitManager collection logic."""

import pytest

from habit import Habit
from manager import HabitManager


def test_manager_starts_with_empty_list():
    """Test that a new manager starts without habits."""
    manager = HabitManager()

    assert manager.list_habits() == []


def test_manager_initializes_with_existing_habits():
    """Test that the manager can start with existing Habit objects."""
    habit = Habit(
        name="10k Steps",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    manager = HabitManager([habit])

    assert manager.list_habits() == [habit]


def test_create_habit_adds_new_habit():
    """Test that create_habit creates and stores a new habit."""
    manager = HabitManager()

    habit = manager.create_habit("Focus Time", "daily")

    assert habit.name == "Focus Time"
    assert habit.periodicity == "daily"
    assert manager.list_habits() == [habit]


def test_create_habit_cleans_and_normalizes_data():
    """Test that create_habit uses Habit validation rules."""
    manager = HabitManager()

    habit = manager.create_habit("  Weekly Reset  ", " WEEKLY ")

    assert habit.name == "Weekly Reset"
    assert habit.periodicity == "weekly"


def test_create_habit_rejects_duplicate_name():
    """Test that duplicate habit names are rejected."""
    manager = HabitManager()
    manager.create_habit("10k Steps", "daily")

    with pytest.raises(ValueError, match="already exists"):
        manager.create_habit("10k Steps", "daily")


def test_duplicate_name_check_is_case_insensitive():
    """Test that duplicate names are detected regardless of letter case."""
    manager = HabitManager()
    manager.create_habit("10k Steps", "daily")

    with pytest.raises(ValueError, match="already exists"):
        manager.create_habit("10K STEPS", "daily")


def test_add_habit_accepts_existing_habit_object():
    """Test that add_habit stores an existing Habit object."""
    manager = HabitManager()
    habit = Habit(
        name="Language Practice",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    added_habit = manager.add_habit(habit)

    assert added_habit == habit
    assert manager.list_habits() == [habit]


def test_add_habit_rejects_non_habit_object():
    """Test that add_habit rejects objects that are not Habit instances."""
    manager = HabitManager()

    with pytest.raises(ValueError, match="Only Habit objects"):
        manager.add_habit("not a habit")


def test_get_habit_returns_matching_habit():
    """Test that get_habit returns a habit by name."""
    manager = HabitManager()
    habit = manager.create_habit("Screen-Free Day", "weekly")

    result = manager.get_habit("Screen-Free Day")

    assert result == habit


def test_get_habit_lookup_is_case_insensitive():
    """Test that get_habit can find names regardless of letter case."""
    manager = HabitManager()
    habit = manager.create_habit("Focus Time", "daily")

    result = manager.get_habit("focus time")

    assert result == habit


def test_get_missing_habit_raises_value_error():
    """Test that requesting an unknown habit raises an error."""
    manager = HabitManager()

    with pytest.raises(ValueError, match="was not found"):
        manager.get_habit("Unknown Habit")


def test_delete_habit_removes_and_returns_habit():
    """Test that delete_habit removes and returns the selected habit."""
    manager = HabitManager()
    habit = manager.create_habit("Weekly Reset", "weekly")

    deleted_habit = manager.delete_habit("Weekly Reset")

    assert deleted_habit == habit
    assert manager.list_habits() == []


def test_delete_missing_habit_raises_value_error():
    """Test that deleting an unknown habit raises an error."""
    manager = HabitManager()

    with pytest.raises(ValueError, match="was not found"):
        manager.delete_habit("Unknown Habit")


def test_complete_habit_records_timestamp():
    """Test that complete_habit records a completion timestamp by habit name."""
    manager = HabitManager()
    manager.create_habit("10k Steps", "daily")

    completion_time = manager.complete_habit(
        "10k Steps",
        "2026-04-06T18:30:00",
    )

    habit = manager.get_habit("10k Steps")

    assert completion_time == "2026-04-06T18:30:00"
    assert habit.completions == ["2026-04-06T18:30:00"]


def test_complete_missing_habit_raises_value_error():
    """Test that completing an unknown habit raises an error."""
    manager = HabitManager()

    with pytest.raises(ValueError, match="was not found"):
        manager.complete_habit("Unknown Habit", "2026-04-06T18:30:00")


def test_complete_habit_rejects_invalid_timestamp():
    """Test that complete_habit rejects invalid timestamps."""
    manager = HabitManager()
    manager.create_habit("Language Practice", "daily")

    with pytest.raises(ValueError, match="completion timestamp"):
        manager.complete_habit("Language Practice", "bad-timestamp")


def test_list_habits_returns_a_copy():
    """Test that list_habits returns a copy of the internal list."""
    manager = HabitManager()
    manager.create_habit("10k Steps", "daily")

    copied_habits = manager.list_habits()
    copied_habits.clear()

    assert len(copied_habits) == 0
    assert len(manager.list_habits()) == 1


def test_empty_lookup_name_raises_value_error():
    """Test that empty lookup names are rejected."""
    manager = HabitManager()

    with pytest.raises(ValueError, match="Habit name"):
        manager.get_habit("   ")
