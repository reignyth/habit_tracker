"""Unit tests for the interactive command-line interface."""

from typing import Iterator

import cli
from habit import Habit
from manager import HabitManager
from storage import load_habits, save_habits


def make_manager_with_habit() -> HabitManager:
    """Create a manager containing one fixed test habit."""
    habit = Habit(
        name="Reading",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )
    return HabitManager([habit])


def patch_inputs(monkeypatch, values) -> None:
    """Patch input() with a sequence of predefined values."""
    responses: Iterator[str] = iter(values)
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(responses))


def test_print_menu_outputs_all_options(capsys):
    """Test that the main menu prints all available options."""
    cli.print_menu()

    output = capsys.readouterr().out

    assert "Habit Tracker" in output
    assert "1. Show all habits" in output
    assert "2. Add new habit" in output
    assert "3. Complete a habit" in output
    assert "4. Delete a habit" in output
    assert "5. Analytics" in output
    assert "6. Load predefined habits" in output
    assert "0. Exit" in output


def test_show_all_habits_outputs_empty_message(capsys):
    """Test that show_all_habits handles an empty manager."""
    manager = HabitManager()

    cli.show_all_habits(manager)

    output = capsys.readouterr().out
    assert "No habits found." in output


def test_show_all_habits_outputs_habit_details(capsys):
    """Test that show_all_habits displays stored habit data."""
    manager = make_manager_with_habit()

    cli.show_all_habits(manager)

    output = capsys.readouterr().out
    assert "Tracked habits:" in output
    assert "Reading" in output
    assert "daily" in output
    assert "created at:" in output
    assert "0 completions" in output


def test_add_new_habit_creates_and_saves_habit(tmp_path, monkeypatch, capsys):
    """Test that add_new_habit creates a habit and saves it to JSON."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["Reading", "daily"])
    manager = HabitManager()

    cli.add_new_habit(manager)

    output = capsys.readouterr().out
    loaded_habits = load_habits(file_path)

    assert "Habit added." in output
    assert manager.list_habits()[0].name == "Reading"
    assert loaded_habits[0].name == "Reading"


def test_add_new_habit_rejects_invalid_periodicity(tmp_path, monkeypatch, capsys):
    """Test that add_new_habit reports invalid user input."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["Reading", "monthly"])
    manager = HabitManager()

    cli.add_new_habit(manager)

    output = capsys.readouterr().out

    assert "Error:" in output
    assert manager.list_habits() == []
    assert not file_path.exists()


def test_complete_a_habit_records_completion_and_saves(tmp_path, monkeypatch, capsys):
    """Test that complete_a_habit records a selected habit completion."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["1"])
    manager = make_manager_with_habit()

    cli.complete_a_habit(manager)

    output = capsys.readouterr().out
    loaded_habits = load_habits(file_path)

    assert "Habit completed at" in output
    assert len(manager.get_habit("Reading").completions) == 1
    assert len(loaded_habits[0].completions) == 1


def test_delete_a_habit_removes_selected_habit_and_saves(tmp_path, monkeypatch, capsys):
    """Test that delete_a_habit removes a selected habit after confirmation."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["1", "yes"])
    manager = make_manager_with_habit()

    cli.delete_a_habit(manager)

    output = capsys.readouterr().out
    loaded_habits = load_habits(file_path)

    assert "Habit deleted." in output
    assert manager.list_habits() == []
    assert loaded_habits == []


def test_delete_a_habit_can_be_canceled(tmp_path, monkeypatch, capsys):
    """Test that delete_a_habit keeps the habit when confirmation is declined."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["1", "no"])
    manager = make_manager_with_habit()

    cli.delete_a_habit(manager)

    output = capsys.readouterr().out

    assert "Deletion canceled." in output
    assert len(manager.list_habits()) == 1
    assert not file_path.exists()


def test_choose_habit_returns_none_for_invalid_number(monkeypatch, capsys):
    """Test that choose_habit rejects an invalid selected number."""
    patch_inputs(monkeypatch, ["99"])
    manager = make_manager_with_habit()

    result = cli.choose_habit(manager)

    output = capsys.readouterr().out
    assert result is None
    assert "Invalid habit number." in output


def test_choose_habit_returns_none_for_non_numeric_input(monkeypatch, capsys):
    """Test that choose_habit rejects non-numeric input."""
    patch_inputs(monkeypatch, ["abc"])
    manager = make_manager_with_habit()

    result = cli.choose_habit(manager)

    output = capsys.readouterr().out
    assert result is None
    assert "Invalid input. Please enter a number." in output


def test_choose_habit_returns_none_when_selection_is_canceled(monkeypatch, capsys):
    """Test that choose_habit cancels selection when input is empty."""
    patch_inputs(monkeypatch, [""])
    manager = make_manager_with_habit()

    result = cli.choose_habit(manager)

    output = capsys.readouterr().out
    assert result is None
    assert "Selection canceled." in output


def test_show_analytics_outputs_required_sections(capsys):
    """Test that show_analytics displays the required analytics sections."""
    manager = make_manager_with_habit()
    manager.complete_habit("Reading", "2026-04-06T09:00:00")

    cli.show_analytics(manager)

    output = capsys.readouterr().out
    assert "All habits:" in output
    assert "Daily habits:" in output
    assert "Weekly habits:" in output
    assert "Longest streak overall: 1 period" in output
    assert "- Reading: 1 period" in output


def test_load_predefined_menu_loads_and_saves_predefined_habits(
    tmp_path,
    monkeypatch,
    capsys,
):
    """Test that load_predefined_menu loads predefined habits after confirmation."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["yes"])
    current_manager = HabitManager()

    new_manager = cli.load_predefined_menu(current_manager)

    output = capsys.readouterr().out
    loaded_habits = load_habits(file_path)

    assert "Predefined habits loaded." in output
    assert len(new_manager.list_habits()) == 5
    assert len(loaded_habits) == 5


def test_load_predefined_menu_keeps_current_manager_when_canceled(
    tmp_path,
    monkeypatch,
    capsys,
):
    """Test that load_predefined_menu keeps current data when confirmation is declined."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["no"])
    current_manager = make_manager_with_habit()

    result = cli.load_predefined_menu(current_manager)

    output = capsys.readouterr().out
    assert result is current_manager
    assert "Predefined habits were not loaded." in output
    assert len(result.list_habits()) == 1
    assert not file_path.exists()


def test_main_exits_when_user_chooses_zero(tmp_path, monkeypatch, capsys):
    """Test that main exits when the user chooses option zero."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["0"])

    cli.main()

    output = capsys.readouterr().out
    assert "Goodbye." in output


def test_main_reports_invalid_option_and_then_exits(tmp_path, monkeypatch, capsys):
    """Test that main reports an invalid menu option and continues."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    patch_inputs(monkeypatch, ["9", "0"])

    cli.main()

    output = capsys.readouterr().out
    assert "Invalid option. Please choose a number from the menu." in output
    assert "Goodbye." in output


def test_main_loads_existing_habits_before_listing(tmp_path, monkeypatch, capsys):
    """Test that main loads saved habits before handling menu actions."""
    file_path = tmp_path / "habits.json"
    monkeypatch.setattr(cli, "DATA_FILE", file_path)
    saved_habit = Habit(
        name="Saved Reading",
        periodicity="daily",
        created_at="2026-04-06T09:00:00",
    )
    save_habits([saved_habit], file_path)
    patch_inputs(monkeypatch, ["1", "0"])

    cli.main()

    output = capsys.readouterr().out
    assert "Saved Reading" in output
    assert "created at:" in output
    assert "0 completions" in output
    assert "Goodbye." in output
