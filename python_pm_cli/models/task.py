class Task:
    """Class representing a Task in a project."""

    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    VALID_STATUSES = {STATUS_PENDING, STATUS_COMPLETED}

    def __init__(self, title: str, status: str = STATUS_PENDING, assigned_to: str = None):
        self.title = title
        self.status = status
        self.assigned_to = assigned_to

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        if not value or not isinstance(value, str) or not value.strip():
            raise ValueError("Task title must be a non-empty string.")
        self._title = value.strip()

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        cleaned_status = str(value).strip().lower()
        if cleaned_status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{value}'. Must be one of: {self.VALID_STATUSES}")
        self._status = cleaned_status

    @property
    def assigned_to(self) -> str:
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value: str):
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Assigned user must be a non-empty string representing their email/name.")
            self._assigned_to = value.strip().lower()
        else:
            self._assigned_to = None

    def mark_completed(self):
        """Helper to mark task as completed."""
        self.status = self.STATUS_COMPLETED

    def to_dict(self) -> dict:
        """Serialize Task object to dictionary."""
        return {
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Deserialize dictionary to Task object."""
        return cls(
            title=data["title"],
            status=data.get("status", cls.STATUS_PENDING),
            assigned_to=data.get("assigned_to")
        )

    def __str__(self) -> str:
        assignee_str = f" (assigned to: {self.assigned_to})" if self.assigned_to else " (unassigned)"
        status_symbol = "✓" if self.status == self.STATUS_COMPLETED else "✗"
        return f"[{status_symbol}] {self.title}{assignee_str}"

    def __repr__(self) -> str:
        return f"Task(title={self.title!r}, status={self.status!r}, assigned_to={self.assigned_to!r})"
