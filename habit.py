"""Define the Habit class used by the habit tracker application."""

from datetime import datetime
from typing import Any, Dict, List, Optional


class Habit:
    """Represent a habit with its name, periodicity, creation date, and completions."""

    VALID_PERIODICITIES = ("daily", "weekly")

    def __init__(
        self,
        name: str,
        periodicity: str,
        created_at: Optional[str] = None,
        completions: Optional[List[str]] = None,
    ) -> None:
        """
        Initialize a habit with validated data.

        Args:
            name (str): Name of the habit task.
            periodicity (str): Habit period. Must be "daily" or "weekly".
            created_at (str, optional): ISO-formatted creation timestamp.
            completions (list[str], optional): ISO-formatted completion timestamps.

        Raises:
            ValueError: If name, periodicity, created_at, or completions are invalid.
        """
        if created_at is None:
            created_at = datetime.now().isoformat(timespec="seconds")

        if completions is None:
            completions = []

        self.name = self._validate_name(name)
        self.periodicity = self._validate_periodicity(periodicity)
        self.created_at = self._validate_timestamp(created_at, "created_at")
        self.completions = self._validate_completion_list(completions)

    def complete(self, timestamp: Optional[str] = None) -> str:
        """
        Record one habit completion and return the stored timestamp.

        Args:
            timestamp (str, optional): ISO-formatted completion timestamp.

        Returns:
            str: The stored completion timestamp.

        Raises:
            ValueError: If the timestamp is invalid.
        """
        if timestamp is None:
            timestamp = datetime.now().isoformat(timespec="seconds")

        completion_time = self._validate_timestamp(
            timestamp,
            "completion timestamp",
        )
        self.completions.append(completion_time)
        return completion_time

    def to_dict(self) -> Dict[str, Any]:
        """Convert the habit into a dictionary that can be saved as JSON."""
        return {
            "name": self.name,
            "periodicity": self.periodicity,
            "created_at": self.created_at,
            "completions": list(self.completions),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Habit":
        """
        Create a Habit object from dictionary data loaded from storage.

        Args:
            data (dict): Dictionary containing habit data.

        Returns:
            Habit: Habit object created from the dictionary.

        Raises:
            ValueError: If the dictionary is missing required habit fields.
        """
        if not isinstance(data, dict):
            raise ValueError("Habit data must be a dictionary")

        required_fields = ("name", "periodicity", "created_at")
        for field in required_fields:
            if field not in data:
                raise ValueError("{0} is required".format(field))

        return cls(
            name=data["name"],
            periodicity=data["periodicity"],
            created_at=data["created_at"],
            completions=data.get("completions", []),
        )

    def __repr__(self) -> str:
        """Return a readable string representation of the habit."""
        return "Habit(name={0!r}, periodicity={1!r})".format(
            self.name,
            self.periodicity,
        )

    @staticmethod
    def _validate_name(name: Any) -> str:
        """Validate and clean the habit name."""
        if not isinstance(name, str):
            raise ValueError("Habit name must be a non-empty string")

        name = name.strip()
        if not name:
            raise ValueError("Habit name must be a non-empty string")

        return name

    @classmethod
    def _validate_periodicity(cls, periodicity: Any) -> str:
        """Validate and normalize the habit periodicity."""
        if not isinstance(periodicity, str):
            raise ValueError("Periodicity must be 'daily' or 'weekly'")

        periodicity = periodicity.strip().lower()
        if periodicity not in cls.VALID_PERIODICITIES:
            raise ValueError("Periodicity must be 'daily' or 'weekly'")

        return periodicity

    @staticmethod
    def _validate_timestamp(timestamp: Any, field_name: str) -> str:
        """Validate that a value is an ISO-formatted timestamp string."""
        if not isinstance(timestamp, str):
            raise ValueError("{0} must be a valid ISO timestamp".format(field_name))

        try:
            datetime.fromisoformat(timestamp)
        except ValueError as exc:
            raise ValueError(
                "{0} must be a valid ISO timestamp".format(field_name)
            ) from exc

        return timestamp

    @classmethod
    def _validate_completion_list(cls, completions: Any) -> List[str]:
        """Validate all completion timestamps in a list."""
        if not isinstance(completions, list):
            raise ValueError("completions must be a list of ISO timestamps")

        return [
            cls._validate_timestamp(timestamp, "completion timestamp")
            for timestamp in completions
        ]
