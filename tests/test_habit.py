"""Unit tests for the Habit domain model."""

import pytest

from habit import Habit


def test_create_habit_with_valid_data():
    """Test that a habit is created with valid data."""
    habit = Habit(
        name="10k Steps",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    assert habit.name == "10k Steps"
    assert habit.periodicity == "daily"
    assert habit.created_at == "2026-04-06T09:00:00"
    assert habit.completions == []


def test_habit_name_is_cleaned():
    """Test that extra spaces are removed from the habit name."""
    habit = Habit(
        name="  Focus Time  ",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    assert habit.name == "Focus Time"


def test_periodicity_is_normalized():
    """Test that periodicity is cleaned and converted to lowercase."""
    habit = Habit(
        name="Weekly Reset",
        periodicity=" WEEKLY ",
        created_at="2026-04-06T09:00:00",
    )

    assert habit.periodicity == "weekly"


def test_complete_adds_timestamp():
    """Test that completing a habit stores the completion timestamp."""
    habit = Habit(
        name="Language Practice",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    completion_time = habit.complete("2026-04-06T18:30:00")

    assert completion_time == "2026-04-06T18:30:00"
    assert habit.completions == ["2026-04-06T18:30:00"]


def test_to_dict_returns_json_friendly_data():
    """Test that a habit can be converted into a dictionary."""
    habit = Habit(
        name="Screen-Free Day",
        periodicity="weekly",
        created_at="2026-04-06T09:00:00",
        completions=["2026-04-12T20:00:00"],
    )

    assert habit.to_dict() == {
        "name": "Screen-Free Day",
        "periodicity": "weekly",
        "created_at": "2026-04-06T09:00:00",
        "completions": ["2026-04-12T20:00:00"],
    }


def test_from_dict_creates_habit():
    """Test that a habit can be created from dictionary data."""
    data = {
        "name": "Weekly Reset",
        "periodicity": "weekly",
        "created_at": "2026-04-06T09:00:00",
        "completions": ["2026-04-13T09:00:00"],
    }

    habit = Habit.from_dict(data)

    assert habit.name == "Weekly Reset"
    assert habit.periodicity == "weekly"
    assert habit.created_at == "2026-04-06T09:00:00"
    assert habit.completions == ["2026-04-13T09:00:00"]


def test_repr_returns_readable_text():
    """Test that repr returns a readable habit representation."""
    habit = Habit(
        name="10k Steps",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    assert repr(habit) == "Habit(name='10k Steps', periodicity='daily')"


def test_empty_name_raises_value_error():
    """Test that an empty habit name is rejected."""
    with pytest.raises(ValueError, match="Habit name"):
        Habit(
            name="   ",
            periodicity="daily",
            created_at="2026-04-06T09:00:00",
        )


def test_non_string_name_raises_value_error():
    """Test that a non-string habit name is rejected."""
    with pytest.raises(ValueError, match="Habit name"):
        Habit(
            name=123,
            periodicity="daily",
            created_at="2026-04-06T09:00:00",
        )


def test_invalid_periodicity_raises_value_error():
    """Test that unsupported periodicity values are rejected."""
    with pytest.raises(ValueError, match="Periodicity"):
        Habit(
            name="Read",
            periodicity="monthly",
            created_at="2026-04-06T09:00:00",
        )


def test_invalid_created_at_raises_value_error():
    """Test that an invalid creation timestamp is rejected."""
    with pytest.raises(ValueError, match="created_at"):
        Habit(
            name="10k Steps",
            periodicity="daily",
            created_at="invalid-date",
        )


def test_invalid_completion_timestamp_raises_value_error():
    """Test that an invalid completion timestamp is rejected."""
    habit = Habit(
        name="Focus Time",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )

    with pytest.raises(ValueError, match="completion timestamp"):
        habit.complete("invalid-date")


def test_invalid_completions_type_raises_value_error():
    """Test that completions must be provided as a list."""
    with pytest.raises(ValueError, match="completions"):
        Habit(
            name="Language Practice",
            periodicity="daily",
            created_at="2026-04-06T09:00:00",
            completions="2026-04-06T09:00:00",
        )


def test_invalid_timestamp_inside_completions_raises_value_error():
    """Test that every completion timestamp in the list is validated."""
    with pytest.raises(ValueError, match="completion timestamp"):
        Habit(
            name="Language Practice",
            periodicity="daily",
            created_at="2026-04-06T09:00:00",
            completions=["bad-timestamp"],
        )


def test_from_dict_requires_dictionary():
    """Test that from_dict rejects non-dictionary input."""
    with pytest.raises(ValueError, match="dictionary"):
        Habit.from_dict(["not", "a", "dictionary"])


def test_from_dict_requires_name():
    """Test that from_dict requires the name field."""
    data = {
        "periodicity": "daily",
        "created_at": "2026-04-06T09:00:00",
        "completions": [],
    }

    with pytest.raises(ValueError, match="name"):
        Habit.from_dict(data)


def test_from_dict_requires_periodicity():
    """Test that from_dict requires the periodicity field."""
    data = {
        "name": "10k Steps",
        "created_at": "2026-04-06T09:00:00",
        "completions": [],
    }

    with pytest.raises(ValueError, match="periodicity"):
        Habit.from_dict(data)


def test_from_dict_requires_created_at():
    """Test that from_dict requires the created_at field."""
    data = {
        "name": "10k Steps",
        "periodicity": "daily",
        "completions": [],
    }

    with pytest.raises(ValueError, match="created_at"):
        Habit.from_dict(data)
