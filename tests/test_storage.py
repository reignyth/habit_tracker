"""Unit tests for JSON habit storage."""

import json

import pytest

from habit import Habit
from storage import load_habits, save_habits


def make_habit(name: str = "10k Steps", periodicity: str = "daily") -> Habit:
    """Create a habit with fixed test data."""
    return Habit(
        name=name,
        periodicity=periodicity,
        created_at="2026-04-06T09:00:00",
        completions=["2026-04-06T18:30:00"],
    )


def test_load_habits_returns_empty_list_when_file_does_not_exist(tmp_path):
    """Test that loading a missing JSON file returns an empty list."""
    file_path = tmp_path / "missing_habits.json"

    habits = load_habits(file_path)

    assert habits == []


def test_load_habits_returns_empty_list_for_empty_file(tmp_path):
    """Test that loading an empty JSON file returns an empty list."""
    file_path = tmp_path / "habits.json"
    file_path.write_text("", encoding="utf-8")

    habits = load_habits(file_path)

    assert habits == []


def test_load_habits_returns_empty_list_for_whitespace_file(tmp_path):
    """Test that loading a whitespace-only JSON file returns an empty list."""
    file_path = tmp_path / "habits.json"
    file_path.write_text("\n   \n", encoding="utf-8")

    habits = load_habits(file_path)

    assert habits == []


def test_save_habits_creates_json_file(tmp_path):
    """Test that save_habits creates a JSON storage file."""
    file_path = tmp_path / "habits.json"
    habit = make_habit()

    save_habits([habit], file_path)

    assert file_path.exists()


def test_save_habits_writes_expected_json_data(tmp_path):
    """Test that save_habits writes the expected JSON structure."""
    file_path = tmp_path / "habits.json"
    habit = make_habit()

    save_habits([habit], file_path)

    data = json.loads(file_path.read_text(encoding="utf-8"))

    assert data == [
        {
            "name": "10k Steps",
            "periodicity": "daily",
            "created_at": "2026-04-06T09:00:00",
            "completions": ["2026-04-06T18:30:00"],
        }
    ]


def test_save_habits_adds_trailing_newline(tmp_path):
    """Test that the saved JSON file ends with a newline."""
    file_path = tmp_path / "habits.json"
    habit = make_habit()

    save_habits([habit], file_path)

    assert file_path.read_text(encoding="utf-8").endswith("\n")


def test_load_habits_creates_habit_objects_from_json(tmp_path):
    """Test that load_habits converts JSON data into Habit objects."""
    file_path = tmp_path / "habits.json"
    file_path.write_text(
        json.dumps(
            [
                {
                    "name": "Weekly Reset",
                    "periodicity": "weekly",
                    "created_at": "2026-04-06T09:00:00",
                    "completions": ["2026-04-13T09:00:00"],
                }
            ]
        ),
        encoding="utf-8",
    )

    habits = load_habits(file_path)

    assert len(habits) == 1
    assert isinstance(habits[0], Habit)
    assert habits[0].name == "Weekly Reset"
    assert habits[0].periodicity == "weekly"
    assert habits[0].created_at == "2026-04-06T09:00:00"
    assert habits[0].completions == ["2026-04-13T09:00:00"]


def test_save_and_load_roundtrip_preserves_habit_data(tmp_path):
    """Test that saving and loading preserves habit data."""
    file_path = tmp_path / "habits.json"
    original_habits = [
        make_habit("10k Steps", "daily"),
        make_habit("Weekly Reset", "weekly"),
    ]

    save_habits(original_habits, file_path)
    loaded_habits = load_habits(file_path)

    assert [habit.to_dict() for habit in loaded_habits] == [
        habit.to_dict() for habit in original_habits
    ]


def test_save_habits_creates_parent_directory(tmp_path):
    """Test that save_habits creates the parent directory if needed."""
    file_path = tmp_path / "data" / "habits.json"
    habit = make_habit()

    save_habits([habit], file_path)

    assert file_path.exists()


def test_save_habits_rejects_non_list_input(tmp_path):
    """Test that save_habits rejects input that is not a list."""
    file_path = tmp_path / "habits.json"

    with pytest.raises(ValueError, match="list of Habit"):
        save_habits("not a list", file_path)


def test_save_habits_rejects_non_habit_items(tmp_path):
    """Test that save_habits rejects list items that are not Habit objects."""
    file_path = tmp_path / "habits.json"

    with pytest.raises(ValueError, match="only Habit objects"):
        save_habits(["not a habit"], file_path)


def test_load_habits_rejects_invalid_json(tmp_path):
    """Test that load_habits rejects invalid JSON."""
    file_path = tmp_path / "habits.json"
    file_path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_habits(file_path)


def test_load_habits_rejects_non_list_json_root(tmp_path):
    """Test that load_habits rejects JSON data that is not a list."""
    file_path = tmp_path / "habits.json"
    file_path.write_text(
        json.dumps(
            {
                "name": "10k Steps",
                "periodicity": "daily",
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="list of habits"):
        load_habits(file_path)


def test_load_habits_rejects_non_dict_entries(tmp_path):
    """Test that load_habits rejects habit entries that are not dictionaries."""
    file_path = tmp_path / "habits.json"
    file_path.write_text(json.dumps(["not a dict"]), encoding="utf-8")

    with pytest.raises(ValueError, match="malformed"):
        load_habits(file_path)


def test_load_habits_rejects_malformed_habit_entry(tmp_path):
    """Test that load_habits rejects habit dictionaries with missing fields."""
    file_path = tmp_path / "habits.json"
    file_path.write_text(
        json.dumps(
            [
                {
                    "name": "10k Steps",
                    "periodicity": "daily",
                }
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="malformed"):
        load_habits(file_path)


def test_load_habits_rejects_invalid_habit_values(tmp_path):
    """Test that load_habits rejects habit dictionaries with invalid values."""
    file_path = tmp_path / "habits.json"
    file_path.write_text(
        json.dumps(
            [
                {
                    "name": "10k Steps",
                    "periodicity": "monthly",
                    "created_at": "2026-04-06T09:00:00",
                    "completions": [],
                }
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="malformed"):
        load_habits(file_path)
