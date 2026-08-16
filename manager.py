"""Manage habit creation, deletion, completion, and listing."""

from typing import Any, List, Optional, Sequence

from habit import Habit


class HabitManager:
    """Manage a collection of Habit objects."""

    def __init__(self, habits: Optional[Sequence[Habit]] = None) -> None:
        """
        Initialize the manager with an optional list of habits.

        Args:
            habits (Sequence[Habit], optional): Existing habits loaded from storage.

        Raises:
            ValueError: If any item in the list is not a Habit object.
            ValueError: If duplicate habit names are found.
        """
        if habits is None:
            habits = []

        self.habits: List[Habit] = []
        for habit in habits:
            self.add_habit(habit)

    def create_habit(self, name: str, periodicity: str) -> Habit:
        """
        Create a new habit and add it to the manager.

        Args:
            name (str): Name of the habit task.
            periodicity (str): Habit period. Must be "daily" or "weekly".

        Returns:
            Habit: The created habit object.

        Raises:
            ValueError: If the habit name is invalid.
            ValueError: If the periodicity is invalid.
            ValueError: If a habit with the same name already exists.
        """
        self._ensure_unique_name(name)

        habit = Habit(name=name, periodicity=periodicity)
        self.habits.append(habit)
        return habit

    def add_habit(self, habit: Habit) -> Habit:
        """
        Add an existing Habit object to the manager.

        Args:
            habit (Habit): Habit object, usually loaded from storage.

        Returns:
            Habit: The added habit object.

        Raises:
            ValueError: If the given object is not a Habit.
            ValueError: If a habit with the same name already exists.
        """
        if not isinstance(habit, Habit):
            raise ValueError("Only Habit objects can be added")

        self._ensure_unique_name(habit.name)
        self.habits.append(habit)
        return habit

    def delete_habit(self, name: str) -> Habit:
        """
        Delete a habit by name.

        Args:
            name (str): Name of the habit to delete.

        Returns:
            Habit: The deleted habit object.

        Raises:
            ValueError: If no matching habit exists.
        """
        index = self._find_habit_index(name)
        return self.habits.pop(index)

    def complete_habit(self, name: str, timestamp: Optional[str] = None) -> str:
        """
        Record a completion for a habit by name.

        Args:
            name (str): Name of the habit to complete.
            timestamp (str, optional): ISO-formatted completion timestamp.

        Returns:
            str: The stored completion timestamp.

        Raises:
            ValueError: If no matching habit exists.
            ValueError: If the timestamp is invalid.
        """
        habit = self.get_habit(name)
        return habit.complete(timestamp)

    def get_habit(self, name: str) -> Habit:
        """
        Return a habit by name.

        Args:
            name (str): Name of the habit.

        Returns:
            Habit: The matching habit object.

        Raises:
            ValueError: If no matching habit exists.
        """
        index = self._find_habit_index(name)
        return self.habits[index]

    def list_habits(self) -> List[Habit]:
        """
        Return all currently managed habits.

        Returns:
            list[Habit]: A copy of the current habit list.
        """
        return list(self.habits)

    def _find_habit_index(self, name: str) -> int:
        """
        Find the list index of a habit by name.

        Args:
            name (str): Name of the habit.

        Returns:
            int: Index of the matching habit.

        Raises:
            ValueError: If the habit name is invalid.
            ValueError: If no matching habit exists.
        """
        clean_name = self._clean_name(name)

        for index, habit in enumerate(self.habits):
            if habit.name.lower() == clean_name.lower():
                return index

        raise ValueError("Habit '{0}' was not found".format(clean_name))

    def _ensure_unique_name(self, name: str) -> None:
        """
        Check that a habit name is unique.

        Args:
            name (str): Name to check.

        Raises:
            ValueError: If the habit name is invalid.
            ValueError: If a habit with the same name already exists.
        """
        clean_name = self._clean_name(name)

        for habit in self.habits:
            if habit.name.lower() == clean_name.lower():
                raise ValueError("Habit '{0}' already exists".format(clean_name))

    @staticmethod
    def _clean_name(name: Any) -> str:
        """
        Validate and clean a habit name used for lookup.

        Args:
            name (str): Habit name.

        Returns:
            str: Cleaned habit name.

        Raises:
            ValueError: If the habit name is not a non-empty string.
        """
        if not isinstance(name, str):
            raise ValueError("Habit name must be a non-empty string")

        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Habit name must be a non-empty string")

        return clean_name
