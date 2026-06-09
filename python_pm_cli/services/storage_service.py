import os
import json
from typing import List, Dict, Optional
from python_pm_cli.models.user import User
from python_pm_cli.models.project import Project
from python_pm_cli.models.task import Task

class StorageService:
    """Service handling local JSON file storage persistence for project tracker data."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.users: Dict[str, User] = {}  # email -> User
        # Store projects in a list, and keep mapping to users
        self.projects: List[Project] = []
        # Many-to-one mapping tracking which project belongs to which user email
        self.project_user_map: Dict[str, str] = {} # project_title -> user_email
        self.load_data()

    def load_data(self):
        """Loads data from JSON file. Handles missing or malformed files gracefully."""
        if not os.path.exists(self.file_path):
            self.users = {}
            self.projects = []
            self.project_user_map = {}
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Reconstruct users
            users_data = data.get("users", [])
            for u_data in users_data:
                try:
                    user = User.from_dict(u_data)
                    self.users[user.email] = user
                except (ValueError, KeyError) as e:
                    print(f"Warning: Skipping malformed user data: {u_data}. Error: {e}")

            # Reconstruct projects and their tasks
            projects_data = data.get("projects", [])
            self.projects = []
            self.project_user_map = {}
            for p_data in projects_data:
                try:
                    project = Project.from_dict(p_data)
                    self.projects.append(project)
                    
                    user_email = p_data.get("user_email")
                    if user_email:
                        self.project_user_map[project.title.lower()] = user_email.lower().strip()
                except (ValueError, KeyError) as e:
                    print(f"Warning: Skipping malformed project data: {p_data}. Error: {e}")

        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading storage file ({e}). Starting with a fresh database.")
            self.users = {}
            self.projects = []
            self.project_user_map = {}

    def save_data(self):
        """Saves current state to JSON file."""
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        
        serialized_users = [user.to_dict() for user in self.users.values()]
        serialized_projects = []
        for project in self.projects:
            p_dict = project.to_dict()
            p_dict["user_email"] = self.project_user_map.get(project.title.lower())
            serialized_projects.append(p_dict)

        data = {
            "users": serialized_users,
            "projects": serialized_projects
        }

        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except IOError as e:
            print(f"Critical: Failed to save data to {self.file_path}: {e}")

    # --- User Management ---
    
    def add_user(self, name: str, email: str) -> User:
        """Add and persist a new user."""
        email_clean = email.strip().lower()
        if email_clean in self.users:
            raise ValueError(f"User with email '{email}' already exists.")
        
        new_user = User(name, email)
        self.users[email_clean] = new_user
        self.save_data()
        return new_user

    def get_user(self, email: str) -> Optional[User]:
        """Get user by email (case-insensitive)."""
        return self.users.get(email.strip().lower())

    def list_users(self) -> List[User]:
        """Return list of all users."""
        return list(self.users.values())

    # --- Project Management ---

    def add_project(self, user_email: str, title: str, description: str, due_date: str) -> Project:
        """Add a new project associated with a user."""
        user = self.get_user(user_email)
        if not user:
            raise ValueError(f"User with email '{user_email}' does not exist. Create the user first.")

        title_lower = title.strip().lower()
        if self.get_project(title):
            raise ValueError(f"Project with title '{title}' already exists.")

        new_project = Project(title, description, due_date)
        self.projects.append(new_project)
        self.project_user_map[title_lower] = user.email
        self.save_data()
        return new_project

    def get_project(self, title: str) -> Optional[Project]:
        """Get a project by title (case-insensitive)."""
        title_lower = title.strip().lower()
        for project in self.projects:
            if project.title.lower() == title_lower:
                return project
        return None

    def list_projects(self, user_email: Optional[str] = None) -> List[Project]:
        """List all projects, optionally filtered by user email."""
        if not user_email:
            return self.projects
        
        email_clean = user_email.strip().lower()
        filtered = []
        for project in self.projects:
            if self.project_user_map.get(project.title.lower()) == email_clean:
                filtered.append(project)
        return filtered

    # --- Task Management ---

    def add_task(self, project_title: str, task_title: str, assigned_to: Optional[str] = None) -> Task:
        """Add a task to a project, optionally assigning it to a user email."""
        project = self.get_project(project_title)
        if not project:
            raise ValueError(f"Project with title '{project_title}' does not exist.")

        if assigned_to:
            user = self.get_user(assigned_to)
            if not user:
                raise ValueError(f"Assigned user with email '{assigned_to}' does not exist.")
            assigned_email = user.email
        else:
            assigned_email = None

        new_task = Task(title=task_title, assigned_to=assigned_email)
        project.add_task(new_task)
        self.save_data()
        return new_task

    def complete_task(self, project_title: str, task_title: str) -> Task:
        """Mark a task in a project as completed."""
        project = self.get_project(project_title)
        if not project:
            raise ValueError(f"Project with title '{project_title}' does not exist.")

        task = project.find_task(task_title)
        if not task:
            raise ValueError(f"Task '{task_title}' not found in project '{project_title}'.")

        task.mark_completed()
        self.save_data()
        return task
