from typing import List
from python_pm_cli.models.task import Task

class Project:
    """Class representing a Project containing one or more tasks."""

    def __init__(self, title: str, description: str, due_date: str, tasks: List[Task] = None):
        self.title = title
        self.description = description
        self.due_date = due_date
        self.tasks = tasks if tasks is not None else []

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        if not value or not isinstance(value, str) or not value.strip():
            raise ValueError("Project title must be a non-empty string.")
        self._title = value.strip()

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        if not isinstance(value, str):
            raise ValueError("Description must be a string.")
        self._description = value.strip()

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        if not value or not isinstance(value, str) or not value.strip():
            raise ValueError("Due date must be a non-empty string.")
        self._due_date = value.strip()

    def add_task(self, task: Task):
        """Add a Task object to the project."""
        if not isinstance(task, Task):
            raise TypeError("Only Task objects can be added to projects.")
        
        # Prevent adding duplicate task titles in the same project
        for t in self.tasks:
            if t.title.lower() == task.title.lower():
                raise ValueError(f"Task with title '{task.title}' already exists in project '{self.title}'.")
        self.tasks.append(task)

    def find_task(self, task_title: str) -> Task:
        """Find a task by title (case-insensitive)."""
        for task in self.tasks:
            if task.title.lower() == task_title.lower():
                return task
        return None

    def to_dict(self) -> dict:
        """Serialize Project object to dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "tasks": [task.to_dict() for task in self.tasks]
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Deserialize dictionary to Project object."""
        tasks_data = data.get("tasks", [])
        tasks = [Task.from_dict(t) for t in tasks_data]
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            due_date=data["due_date"],
            tasks=tasks
        )

    def __str__(self) -> str:
        completed_tasks = sum(1 for t in self.tasks if t.status == Task.STATUS_COMPLETED)
        total_tasks = len(self.tasks)
        progress = f"({completed_tasks}/{total_tasks} completed)" if total_tasks > 0 else "(no tasks)"
        return f"Project: {self.title} - {self.description} [Due: {self.due_date}] {progress}"

    def __repr__(self) -> str:
        return f"Project(title={self.title!r}, description={self.description!r}, due_date={self.due_date!r}, tasks={self.tasks!r})"
