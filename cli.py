"""Provide the interactive command-line interface for the habit tracker."""

from typing import Optional

from analytics import (
    get_all_habits,
    get_habits_by_periodicity,
    get_longest_streak_all,
    get_longest_streak_for,
)
from fixtures import load_predefined_habits
from habit import Habit
from manager import HabitManager
from storage import DEFAULT_FILE, load_habits, save_habits


DATA_FILE = DEFAULT_FILE


def main() -> None:
    """Run the main interactive menu until the user exits."""
    manager = _load_manager()

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_all_habits(manager)
        elif choice == "2":
            add_new_habit(manager)
        elif choice == "3":
            complete_a_habit(manager)
        elif choice == "4":
            delete_a_habit(manager)
        elif choice == "5":
            show_analytics(manager)
        elif choice == "6":
            manager = load_predefined_menu(manager)
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please choose a number from the menu.")


def _load_manager() -> HabitManager:
    """
    Load saved habits from JSON storage and return a HabitManager.

    Returns:
        HabitManager: Manager containing habits loaded from storage.
    """
    try:
        habits = load_habits(DATA_FILE)
        return HabitManager(habits)
    except ValueError as error:
        print("Could not load habits: {0}".format(error))
        return HabitManager()


def print_menu() -> None:
    """Print the main menu."""
    print("\n" + "-" * 40)
    print("Habit Tracker")
    print("-" * 40)
    print("1. Show all habits")
    print("2. Add new habit")
    print("3. Complete a habit")
    print("4. Delete a habit")
    print("5. Analytics")
    print("6. Load predefined habits (overwrite current data)")
    print("0. Exit")


def format_timestamp(timestamp: str) -> str:
    """Return a timestamp in a user-friendly display format."""
    return timestamp.replace("T", " ")


def format_period_count(count: int) -> str:
    """Return a period count with the correct singular or plural label."""
    label = "period" if count == 1 else "periods"
    return "{0} {1}".format(count, label)


def format_completion_count(count: int) -> str:
    """Return a completion count with the correct singular or plural label."""
    label = "completion" if count == 1 else "completions"
    return "{0} {1}".format(count, label)


def show_all_habits(manager: HabitManager) -> None:
    """
    Display all tracked habits with their period, creation date, and completion count.

    Args:
        manager (HabitManager): Manager containing the current habits.
    """
    habits = get_all_habits(manager.list_habits())

    if len(habits) == 0:
        print("No habits found.")
        return

    print("\nTracked habits:")
    for index, habit in enumerate(habits, start=1):
        print(
            "{0}. {1} ({2}) - created at: {3} - {4}".format(
                index,
                habit.name,
                habit.periodicity,
                format_timestamp(habit.created_at),
                format_completion_count(len(habit.completions)),
            )
        )


def add_new_habit(manager: HabitManager) -> None:
    """
    Create a new habit from user input and save it to JSON storage.

    Args:
        manager (HabitManager): Manager used to create and store habits.
    """
    name = input("Enter habit name: ").strip()
    periodicity = input("Enter periodicity (daily/weekly): ").strip()

    try:
        manager.create_habit(name, periodicity)
    except ValueError as error:
        print("Error: {0}".format(error))
        return

    save_habits(manager.list_habits(), DATA_FILE)
    print("Habit added.")


def complete_a_habit(manager: HabitManager) -> None:
    """
    Record a completion for a selected habit and save the updated data.

    Args:
        manager (HabitManager): Manager containing the current habits.
    """
    habit = choose_habit(manager)
    if habit is None:
        return

    try:
        completion_time = manager.complete_habit(habit.name)
    except ValueError as error:
        print("Error: {0}".format(error))
        return

    save_habits(manager.list_habits(), DATA_FILE)
    print("Habit completed at {0}.".format(format_timestamp(completion_time)))


def delete_a_habit(manager: HabitManager) -> None:
    """
    Delete a selected habit after confirmation and save the updated data.

    Args:
        manager (HabitManager): Manager containing the current habits.
    """
    habit = choose_habit(manager)
    if habit is None:
        return

    confirm = (
        input("Delete '{0}'? Type yes to confirm: ".format(habit.name)).strip().lower()
    )

    if confirm != "yes":
        print("Deletion canceled.")
        return

    try:
        manager.delete_habit(habit.name)
    except ValueError as error:
        print("Error: {0}".format(error))
        return

    save_habits(manager.list_habits(), DATA_FILE)
    print("Habit deleted.")


def choose_habit(manager: HabitManager) -> Optional[Habit]:
    """
    Ask the user to select a habit and return the selected object.

    Args:
        manager (HabitManager): Manager containing the current habits.

    Returns:
        Habit or None: Selected habit, or None when the selection is canceled.
    """
    habits = manager.list_habits()

    if len(habits) == 0:
        print("No habits found.")
        return None

    print("\nSelect a habit:")
    for index, habit in enumerate(habits, start=1):
        print("{0}. {1} ({2})".format(index, habit.name, habit.periodicity))

    raw_choice = input("Enter habit number or press Enter to cancel: ").strip()

    if raw_choice == "":
        print("Selection canceled.")
        return None

    try:
        selected_index = int(raw_choice) - 1
    except ValueError:
        print("Invalid input. Please enter a number.")
        return None

    if selected_index < 0 or selected_index >= len(habits):
        print("Invalid habit number.")
        return None

    return habits[selected_index]


def show_analytics(manager: HabitManager) -> None:
    """
    Display the required analytics for all tracked habits.

    Args:
        manager (HabitManager): Manager containing the current habits.
    """
    habits = manager.list_habits()

    if len(habits) == 0:
        print("No habits found.")
        return

    print("\nAll habits:")
    for habit in get_all_habits(habits):
        print("- {0} ({1})".format(habit.name, habit.periodicity))

    print("\nDaily habits:")
    for habit in get_habits_by_periodicity(habits, "daily"):
        print("- {0}".format(habit.name))

    print("\nWeekly habits:")
    for habit in get_habits_by_periodicity(habits, "weekly"):
        print("- {0}".format(habit.name))

    print(
        "\nLongest streak overall: {0}".format(
            format_period_count(get_longest_streak_all(habits))
        )
    )

    print("\nStreak by habit:")
    for habit in habits:
        print(
            "- {0}: {1}".format(
                habit.name,
                format_period_count(get_longest_streak_for(habit)),
            )
        )


def load_predefined_menu(current_manager: HabitManager) -> HabitManager:
    """
    Load predefined habits after confirmation and overwrite saved data.

    Args:
        current_manager (HabitManager): Current manager before overwriting data.

    Returns:
        HabitManager: Manager containing predefined or unchanged habits.
    """
    confirm = (
        input("This will overwrite current data. Type yes to continue: ")
        .strip()
        .lower()
    )

    if confirm != "yes":
        print("Predefined habits were not loaded.")
        return current_manager

    try:
        habits = load_predefined_habits(DATA_FILE)
        new_manager = HabitManager(habits)
    except ValueError as error:
        print("Could not load predefined habits: {0}".format(error))
        return current_manager

    print("Predefined habits loaded.")
    return new_manager


if __name__ == "__main__":
    main()
