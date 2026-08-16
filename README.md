# Habit Tracker

A command-line application for creating, completing, storing, and analyzing daily and weekly habits.

The `Habit` and `HabitManager` classes contain the object-oriented part of the project. The functional part is in `analytics.py`: its functions receive habit objects and return results without accessing files or user input. Habit data is stored in JSON and remains available between sessions.

## Features

- Create, list, complete, and delete habits
- Daily and weekly periodicities
- Habit data is saved automatically between sessions
- Five predefined habits with four weeks of tracking data
- Filtering by daily or weekly periodicity
- Longest streak for one habit or across all habits
- Validation of stored data and user input
- Automated tests with `pytest`

## Project Structure

```text
oofpp_habits_project/
├── analytics.py
├── cli.py
├── fixtures.py
├── habit.py
├── main.py
├── manager.py
├── storage.py
├── requirements.txt
├── README.md
├── .gitignore
├── screenshots/
│   ├── analytics_output.png
│   └── tests_passed.png
└── tests/
    ├── test_analytics.py
    ├── test_cli.py
    ├── test_fixtures.py
    ├── test_habit.py
    ├── test_manager.py
    └── test_storage.py
```

| File | Responsibility |
|---|---|
| `habit.py` | Defines and validates one habit |
| `manager.py` | Manages the habit collection |
| `storage.py` | Saves and loads JSON data |
| `analytics.py` | Filters habits and calculates streaks |
| `fixtures.py` | Builds and saves the predefined dataset |
| `cli.py` | Handles the interactive user flow |
| `main.py` | Starts the application |
| `tests/` | Contains the unit test suite |

## Requirements and Installation

- Python 3.7 or newer
- `pytest` 7.4.4 for testing

The application itself uses only the Python standard library. The project was tested with Python 3.9.6.

From the project root, create a virtual environment and install the requirements.

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Running the Application

From the project root, run:

```bash
python3 main.py
```

On Windows, use:

```powershell
python main.py
```

The main menu provides all user actions:

```text
----------------------------------------
Habit Tracker
----------------------------------------
1. Show all habits
2. Add new habit
3. Complete a habit
4. Delete a habit
5. Analytics
6. Load predefined habits (overwrite current data)
0. Exit
```

### Using the Menu

| Option | Action |
|---:|---|
| `1` | Show all current habits |
| `2` | Enter a name and periodicity to create a habit |
| `3` | Select a habit and record a completion |
| `4` | Select a habit and type `yes` to delete it |
| `5` | Show habits by periodicity and calculate streaks |
| `6` | Type `yes` to replace current data with the predefined dataset |
| `0` | Exit the application |

Example: create a daily habit with option `2`:

```text
Enter habit name: Reading
Enter periodicity (daily/weekly): daily
Habit added.
```

Then record a completion with option `3`:

```text
Select a habit:
1. Reading (daily)
Enter habit number or press Enter to cancel: 1
Habit completed at 2026-05-05 12:14:02.
```

Options `2`, `3`, `4`, and `6` save changes immediately. Press Enter at a habit selection prompt to cancel without making changes.

## Predefined Habit Data

The predefined dataset contains five habits:

| Habit | Periodicity | Tracking span | Expected longest streak |
|---|---:|---:|---:|
| 10k Steps | daily | 28 days | 28 periods |
| Focus Time | daily | 28 days | 17 periods |
| Language Practice | daily | 28 days | 12 periods |
| Weekly Reset | weekly | 4 weeks | 4 periods |
| Screen-Free Day | weekly | 4 weeks | 2 periods |

Some periods are intentionally missed to create streak breaks. The same dataset is used as a test fixture for validating daily and weekly streak calculations.

## Streak Rules

| Periodicity | Completed period |
|---|---|
| `daily` | One unique calendar date |
| `weekly` | One unique ISO calendar week |

A streak is the longest sequence of consecutive completed periods. Multiple completions within the same day or ISO week count as one completed period.

## Analytics

`analytics.py` contains the four functions required by the portfolio guidelines:

| Function | Result |
|---|---|
| `get_all_habits(habits)` | A list of all tracked habits |
| `get_habits_by_periodicity(habits, periodicity)` | Habits matching `daily` or `weekly` |
| `get_longest_streak_all(habits)` | The longest streak across all habits |
| `get_longest_streak_for(habit)` | The longest streak for one habit |

`calculate_streak(habit)` is an internal analytics helper. The analytics functions receive habit objects, return results, and do not access files or request user input.

After loading the predefined data, option `5` returns:

```text
Longest streak overall: 28 periods

Streak by habit:
- 10k Steps: 28 periods
- Focus Time: 17 periods
- Language Practice: 12 periods
- Weekly Reset: 4 periods
- Screen-Free Day: 2 periods
```

## Data Storage

Habit data is saved in `habits.json`, which is created automatically when data is first saved. Each record contains:

- habit name
- periodicity
- creation timestamp
- completion timestamps

```json
[
  {
    "name": "10k Steps",
    "periodicity": "daily",
    "created_at": "2026-04-06T09:00:00",
    "completions": [
      "2026-04-06T09:00:00",
      "2026-04-07T09:00:00"
    ]
  }
]
```

JSON is sufficient for this local single-user project and keeps the stored data readable.

## Running the Tests

Run the complete suite from the project root:

```bash
python3 -m pytest
```

On Windows, use:

```powershell
python -m pytest
```

Expected result:

```text
101 passed
```

The suite covers:

- habit creation, validation, completion, and serialization
- manager creation, lookup, state updates, and deletion
- all four required analytics functions
- daily and weekly streak calculations
- missed periods and duplicate completions
- predefined four-week fixture data
- JSON persistence and malformed data
- CLI actions, input validation, cancel flows, and save behavior

Individual test files can be run with:

```bash
python3 -m pytest tests/test_habit.py
python3 -m pytest tests/test_manager.py
python3 -m pytest tests/test_analytics.py
python3 -m pytest tests/test_storage.py
python3 -m pytest tests/test_fixtures.py
python3 -m pytest tests/test_cli.py
```

## Design

```text
User → main.py → cli.py
                   ├── HabitManager → Habit
                   ├── storage.py ↔ habits.json
                   ├── analytics.py
                   └── fixtures.py → Habit and storage.py
```

The modules separate user interaction, domain logic, persistence, fixture creation, and analytics. This keeps the analytics functions independent from storage and makes the application easier to test.

## Screenshots

### Analytics Output

![Analytics output](screenshots/analytics_output.png)

### Test Results

![Test results](screenshots/tests_passed.png)

## Repository Hygiene

Runtime and local development files are excluded through `.gitignore`:

```text
habits.json
__pycache__/
.pytest_cache/
*.pyc
.DS_Store
.venv/
venv/
```

Predefined data can be generated at any time using menu option `6`. Therefore, excluding `habits.json` from the repository does not affect the application's functionality.
