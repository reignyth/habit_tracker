"""Save and load habit data using JSON storage."""

import json
from pathlib import Path
from typing import List, Union

from habit import Habit


DEFAULT_FILE = Path("habits.json")


def load_habits(file_path: Union[str, Path] = DEFAULT_FILE) -> List[Habit]:
    """
    Load habits from a JSON file.

    Args:
        file_path (str | Path, optional): Path to the JSON storage file.

    Returns:
        list[Habit]: Habit objects loaded from storage.

    Raises:
        ValueError: If the storage file contains invalid JSON.
        ValueError: If the stored data has an invalid structure.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        return []

    raw_text = file_path.read_text(encoding="utf-8")
    if raw_text.strip() == "":
        return []

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON in storage file") from exc

    if not isinstance(data, list):
        raise ValueError("Stored data must be a list of habits")

    habits = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Stored habit entry is malformed")

        try:
            habits.append(Habit.from_dict(item))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Stored habit entry is malformed") from exc

    return habits


def save_habits(
    habits: List[Habit],
    file_path: Union[str, Path] = DEFAULT_FILE,
) -> None:
    """
    Save habits to a JSON file.

    Args:
        habits (list[Habit]): Habit objects to save.
        file_path (str | Path, optional): Path to the JSON storage file.

    Raises:
        ValueError: If habits is not a list.
        ValueError: If any item is not a Habit object.
    """
    if not isinstance(habits, list):
        raise ValueError("habits must be a list of Habit objects")

    for habit in habits:
        if not isinstance(habit, Habit):
            raise ValueError("habits must contain only Habit objects")

    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    data = [habit.to_dict() for habit in habits]

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
        file.write("\n")
