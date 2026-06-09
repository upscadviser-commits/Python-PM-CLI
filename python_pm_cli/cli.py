import argparse
import sys
import os
from python_pm_cli import __version__
from python_pm_cli.services.storage_service import StorageService
from python_pm_cli.services.ai_client import AIClient
from python_pm_cli.utils import (
    print_success,
    print_error,
    print_warning,
    print_users_table,
    print_projects_table,
    print_tasks_table,
    print_project_ai_summary
)

# Set default data storage path relative to project structure
DEFAULT_DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)
DEFAULT_DATA_FILE = os.path.join(DEFAULT_DATA_DIR, "project_data.json")

def parse_args(args):
    """Define subcommands and options for the CLI tracker application."""
    parser = argparse.ArgumentParser(
        description="Python PM CLI - Command-Line Project Tracker System."
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"python_pm_cli v{__version__}",
        help="Show version and exit"
    )
    
    parser.add_argument(
        "--db",
        default=DEFAULT_DATA_FILE,
        help=f"Path to data file (default: {DEFAULT_DATA_FILE})"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # add-user command
    parser_add_user = subparsers.add_parser("add-user", help="Register a new user")
    parser_add_user.add_argument("--name", required=True, help="Full name of the user")
    parser_add_user.add_argument("--email", required=True, help="Unique email address of the user")

    # list-users command
    subparsers.add_parser("list-users", help="List all registered users")

    # add-project command
    parser_add_project = subparsers.add_parser("add-project", help="Create a new project associated with a user")
    parser_add_project.add_argument("--user", required=True, help="Email of the user owning this project")
    parser_add_project.add_argument("--title", required=True, help="Unique title of the project")
    parser_add_project.add_argument("--description", default="", help="Short description of the project")
    parser_add_project.add_argument("--due-date", required=True, help="Project due date (e.g. YYYY-MM-DD)")

    # list-projects command
    parser_list_projects = subparsers.add_parser("list-projects", help="List projects, optionally filtered by user")
    parser_list_projects.add_argument("--user", help="Filter projects by owner email")

    # add-task command
    parser_add_task = subparsers.add_parser("add-task", help="Add a task to a project")
    parser_add_task.add_argument("--project", required=True, help="Title of the project")
    parser_add_task.add_argument("--title", required=True, help="Title of the task")
    parser_add_task.add_argument("--assigned-to", help="Email of the user assigned to this task (optional)")

    # list-tasks command
    parser_list_tasks = subparsers.add_parser("list-tasks", help="List all tasks in a project")
    parser_list_tasks.add_argument("--project", required=True, help="Title of the project")

    # complete-task command
    parser_complete_task = subparsers.add_parser("complete-task", help="Mark a task as completed")
    parser_complete_task.add_argument("--project", required=True, help="Title of the project")
    parser_complete_task.add_argument("--task", required=True, help="Title of the task")

    # summarize-project command
    parser_summarize = subparsers.add_parser("summarize-project", help="Generate AI summary and risk assessment for a project")
    parser_summarize.add_argument("--project", required=True, help="Title of the project to analyze")

    return parser.parse_args(args)

def main(args=None):
    if args is None:
        args = sys.argv[1:]

    parsed_args = parse_args(args)
    
    if not parsed_args.command:
        print("Python Project Manager CLI")
        print("Use -h or --help to see available subcommands.")
        sys.exit(0)

    # Initialize the Storage Service
    storage = StorageService(parsed_args.db)

    try:
        if parsed_args.command == "add-user":
            user = storage.add_user(parsed_args.name, parsed_args.email)
            print_success(f"Successfully registered user: {user.name} ({user.email})")

        elif parsed_args.command == "list-users":
            users = storage.list_users()
            print_users_table(users)

        elif parsed_args.command == "add-project":
            project = storage.add_project(
                user_email=parsed_args.user,
                title=parsed_args.title,
                description=parsed_args.description,
                due_date=parsed_args.due_date
            )
            print_success(f"Successfully created project '{project.title}' for user {parsed_args.user}")

        elif parsed_args.command == "list-projects":
            projects = storage.list_projects(parsed_args.user)
            print_projects_table(projects, storage.project_user_map)

        elif parsed_args.command == "add-task":
            task = storage.add_task(
                project_title=parsed_args.project,
                task_title=parsed_args.title,
                assigned_to=parsed_args.assigned_to
            )
            assignee_msg = f" assigned to {parsed_args.assigned_to}" if parsed_args.assigned_to else ""
            print_success(f"Added task '{task.title}' to project '{parsed_args.project}'{assignee_msg}")

        elif parsed_args.command == "list-tasks":
            project = storage.get_project(parsed_args.project)
            if not project:
                print_error(f"Project '{parsed_args.project}' does not exist.")
                sys.exit(1)
            print_tasks_table(project)

        elif parsed_args.command == "complete-task":
            task = storage.complete_task(parsed_args.project, parsed_args.task)
            print_success(f"Marked task '{task.title}' in project '{parsed_args.project}' as COMPLETED.")

        elif parsed_args.command == "summarize-project":
            project = storage.get_project(parsed_args.project)
            if not project:
                print_error(f"Project '{parsed_args.project}' does not exist.")
                sys.exit(1)
            
            print("Analyzing project data and contacting summary service...")
            ai_client = AIClient()
            summary = ai_client.generate_project_summary(project)
            print_project_ai_summary(project.title, summary)

    except ValueError as ve:
        print_error(str(ve))
        sys.exit(1)
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
