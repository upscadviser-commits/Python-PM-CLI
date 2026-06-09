import unittest
from unittest.mock import patch, MagicMock
import io
import os
import sys
import tempfile
import shutil

from python_pm_cli.models import Person, User, Project, Task
from python_pm_cli.services.storage_service import StorageService
from python_pm_cli.services.ai_client import AIClient
from python_pm_cli.cli import parse_args, main

class TestModels(unittest.TestCase):
    """Verify OOP properties, constraints, and methods."""

    def test_person_validation(self):
        # Valid name
        p = Person("John Doe")
        self.assertEqual(p.name, "John Doe")
        
        # Invalid names
        with self.assertRaises(ValueError):
            Person("")
        with self.assertRaises(ValueError):
            Person("   ")
        with self.assertRaises(ValueError):
            Person(None)

    def test_user_email_validation(self):
        # Valid email
        u = User("Alice", "alice@example.com")
        self.assertEqual(u.email, "alice@example.com")

        # Invalid emails
        with self.assertRaises(ValueError):
            User("Alice", "invalid-email")
        with self.assertRaises(ValueError):
            User("Alice", "alice@")
        with self.assertRaises(ValueError):
            User("Alice", "@example.com")

    def test_task_status_validation(self):
        t = Task("Implement CLI")
        self.assertEqual(t.status, Task.STATUS_PENDING)

        t.mark_completed()
        self.assertEqual(t.status, Task.STATUS_COMPLETED)

        # Invalid statuses
        with self.assertRaises(ValueError):
            t.status = "in-progress"

    def test_project_add_duplicate_task(self):
        p = Project("Project A", "Desc", "2026-12-31")
        t1 = Task("Task 1")
        p.add_task(t1)
        
        # Duplicate name should raise error
        t2 = Task("task 1")
        with self.assertRaises(ValueError):
            p.add_task(t2)


class TestStorageService(unittest.TestCase):
    """Verify local file database CRUD operations and relationships."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_db.json")
        self.storage = StorageService(self.db_path)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_user_persistence(self):
        # Create user
        self.storage.add_user("Alice", "alice@example.com")
        
        # Reload and check
        new_storage = StorageService(self.db_path)
        user = new_storage.get_user("alice@example.com")
        self.assertIsNotNone(user)
        self.assertEqual(user.name, "Alice")

    def test_project_assignment_requires_user(self):
        # Try to add project for unregistered user
        with self.assertRaises(ValueError):
            self.storage.add_project("none@example.com", "Project Alpha", "Desc", "2026-12-31")

    def test_project_and_tasks_persistence(self):
        # Register user and project
        self.storage.add_user("Alice", "alice@example.com")
        self.storage.add_project("alice@example.com", "CLI Tracker", "Desc", "2026-12-31")
        
        # Add tasks
        self.storage.add_task("CLI Tracker", "Task 1", "alice@example.com")
        self.storage.add_task("CLI Tracker", "Task 2")  # Unassigned

        # Complete a task
        self.storage.complete_task("CLI Tracker", "Task 1")

        # Reload database
        new_storage = StorageService(self.db_path)
        project = new_storage.get_project("CLI Tracker")
        self.assertIsNotNone(project)
        self.assertEqual(len(project.tasks), 2)
        
        t1 = project.find_task("Task 1")
        t2 = project.find_task("Task 2")
        
        self.assertEqual(t1.status, Task.STATUS_COMPLETED)
        self.assertEqual(t1.assigned_to, "alice@example.com")
        self.assertEqual(t2.status, Task.STATUS_PENDING)
        self.assertIsNone(t2.assigned_to)


class TestAIClient(unittest.TestCase):
    """Verify AI summarizer service and fallback behavior."""

    def test_heuristic_fallback_generation(self):
        client = AIClient(api_key=None)  # Force offline mode
        project = Project("Test Project", "Heuristic test", "2026-12-31")
        project.add_task(Task("Task 1", status=Task.STATUS_COMPLETED))
        project.add_task(Task("Task 2", assigned_to="bob@example.com"))
        project.add_task(Task("Task 3"))  # Unassigned

        summary = client.generate_project_summary(project)
        self.assertIn("[AI Service Offline/Not Configured - Showing Heuristic Summary]", summary)
        self.assertIn("Project 'Test Project'", summary)
        self.assertIn("Task 3", summary)


class TestCLIExecution(unittest.TestCase):
    """Verify CLI subcommands mapping and stdout printing."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "cli_test_db.json")

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_full_cli_flow(self, mock_stdout):
        # 1. Add user
        main(["--db", self.db_path, "add-user", "--name", "Alex", "--email", "alex@example.com"])
        self.assertIn("Successfully registered user", mock_stdout.getvalue())

        # 2. List users
        mock_stdout.seek(0)
        mock_stdout.truncate(0)
        main(["--db", self.db_path, "list-users"])
        self.assertIn("Alex", mock_stdout.getvalue())
        self.assertIn("alex@example.com", mock_stdout.getvalue())

        # 3. Add project
        mock_stdout.seek(0)
        mock_stdout.truncate(0)
        main(["--db", self.db_path, "add-project", "--user", "alex@example.com", "--title", "CLI", "--due-date", "2026-06-30"])
        self.assertIn("Successfully created project", mock_stdout.getvalue())

        # 4. Add task
        mock_stdout.seek(0)
        mock_stdout.truncate(0)
        main(["--db", self.db_path, "add-task", "--project", "CLI", "--title", "CLI Design", "--assigned-to", "alex@example.com"])
        self.assertIn("Added task", mock_stdout.getvalue())

        # 5. Complete task
        mock_stdout.seek(0)
        mock_stdout.truncate(0)
        main(["--db", self.db_path, "complete-task", "--project", "CLI", "--task", "CLI Design"])
        self.assertIn("COMPLETED", mock_stdout.getvalue())

        # 6. Project summary
        mock_stdout.seek(0)
        mock_stdout.truncate(0)
        main(["--db", self.db_path, "summarize-project", "--project", "CLI"])
        self.assertIn("AI Project Analysis", mock_stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
