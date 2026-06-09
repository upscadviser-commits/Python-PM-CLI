# Python PM CLI - Multi-User Project Tracker System

A modern, clean Python-based Command-Line Interface (CLI) application that manages a simulated multi-user project tracker system. It implements object-oriented programming (OOP), file-based JSON persistence, beautiful console formatting using `rich`, and a reusable Gemini AI client service (with rule-based fallback).

---

## File Structure

```
python_pm_cli/
├── pyproject.toml               # Package configurations and entrypoints
├── requirements.txt             # Third-party PyPI dependencies
├── README.md                    # Project documentation
├── main.py                      # CLI wrapper entry script
├── python_pm_cli/               # Source package
│   ├── __init__.py              # Package markers
│   ├── cli.py                   # Subcommands registration and parsing logic
│   ├── models/                  # OOP representations
│   │   ├── __init__.py
│   │   ├── person.py            # Base Person model (name validation)
│   │   ├── user.py              # User model inheriting from Person
│   │   ├── project.py           # Project model (list of Tasks)
│   │   └── task.py              # Task model (status, assignee)
│   ├── services/                # Business logic services
│   │   ├── __init__.py
│   │   ├── storage_service.py   # JSON file-system loading and saving
│   │   └── ai_client.py         # Gemini AI Summarizer (with offline fallback)
│   └── utils/                   # Shared utilities
│       ├── __init__.py
│       └── formatters.py        # Pretty printing console tables and panels (using Rich)
├── tests/                       # Unit tests suite
│   ├── __init__.py
│   └── test_cli.py              # CLI, service, model, and AI client test cases
└── data/
    └── project_data.json        # Database persistence storage file
```

---

## Key Features

1.  **Strict OOP Structure**: Models use inheritance (`Person` → `User`) and properties (`@property` + setters) to enforce name, email formats, and task statuses.
2.  **Local JSON Persistence**: `StorageService` manages loading/saving projects, tasks, and users to a JSON file. If the file is missing or corrupted, it recovers gracefully using exceptions.
3.  **Command-Line Interface**: Implemented via `argparse` with structured commands (`add-user`, `add-project`, `add-task`, `complete-task`, `list-users`, `list-projects`, `list-tasks`, `summarize-project`).
4.  **Aesthetics Rendering**: Utilizes the PyPI package `rich` to draw tables, status icons, and panels to make CLI interactions premium and elegant.
5.  **Gemini AI Summarization Client**: Features a reusable `AIClient` utilizing `google-genai`. If a `GEMINI_API_KEY` is present, it uses Gemini to synthesize a project status, risk analysis, and next steps. If offline or no key is present, it falls back to a custom heuristic rules engine.

---

## Installation & Setup

Ensure you have Python 3.10+ installed.

### 1. Set Up Environment & Dependencies

Install required libraries from `requirements.txt`:

```bash
pip install -r requirements.txt
```

*(Optional)* Or install in editable developer mode:

```bash
pip install -e .
```

### 2. Configure Gemini AI API Key (Optional)

To enable Gemini AI summary generation, set the `GEMINI_API_KEY` environment variable:

On macOS/Linux:
```bash
export GEMINI_API_KEY="your-api-key-here"
```

If not set, the tool automatically uses the built-in offline rules engine to compile a summary without failing.

---

## How to Run the CLI

You can run the CLI tool using `main.py` directly:

```bash
python3 main.py <command> [arguments]
```

Or using the Python module execution syntax:

```bash
python3 -m python_pm_cli <command> [arguments]
```

### Example Walkthrough Commands

1.  **Add a new User**:
    ```bash
    python3 main.py add-user --name "Alex" --email "alex@example.com"
    ```
2.  **Add a Project to a User**:
    ```bash
    python3 main.py add-project --user "alex@example.com" --title "CLI Tool" --description "Build project tracker" --due-date "2026-06-30"
    ```
3.  **List Projects**:
    ```bash
    python3 main.py list-projects
    ```
4.  **Add Tasks to the Project**:
    ```bash
    python3 main.py add-task --project "CLI Tool" --title "Implement add-task command" --assigned-to "alex@example.com"
    python3 main.py add-task --project "CLI Tool" --title "Implement summarize-project command"
    ```
5.  **List Tasks**:
    ```bash
    python3 main.py list-tasks --project "CLI Tool"
    ```
6.  **Complete a Task**:
    ```bash
    python3 main.py complete-task --project "CLI Tool" --task "Implement add-task command"
    ```
7.  **Summarize Project**:
    ```bash
    python3 main.py summarize-project --project "CLI Tool"
    ```

---

## Running the Unit Tests

You can execute all the automated unit tests covering models, persistence, and CLI commands:

```bash
python3 -m unittest discover -s tests
```

---

## Known Issues or Limitations

*   **Project Title Uniqueness**: Project titles are unique case-insensitively, which is used to associate tasks and retrieve projects.
*   **JSON Performance**: For very large datasets, reading/writing the whole JSON database on every command might scale slowly. (For typical CLI use-cases, it runs instantly).
