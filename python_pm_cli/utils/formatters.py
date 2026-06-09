from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from python_pm_cli.models.user import User
from python_pm_cli.models.project import Project
from python_pm_cli.models.task import Task

console = Console()

def print_success(message: str):
    """Print success message in green."""
    console.print(f"[bold green]✓[/bold green] {message}")

def print_error(message: str):
    """Print error message in red."""
    console.print(f"[bold red]✗ Error:[/bold red] {message}")

def print_warning(message: str):
    """Print warning message in yellow."""
    console.print(f"[bold yellow]! Warning:[/bold yellow] {message}")

def print_users_table(users: List[User]):
    """Renders a clean list of users in a Rich Table."""
    if not users:
        console.print("[yellow]No users found in database.[/yellow]")
        return

    table = Table(title="Registered Users", header_style="bold magenta", border_style="cyan")
    table.add_column("Name", style="bold white", width=25)
    table.add_column("Email Address", style="green", width=35)

    for user in users:
        table.add_row(user.name, user.email)

    console.print(table)

def print_projects_table(projects: List[Project], users_map: dict = None):
    """Renders projects in a Rich Table, showing owners and progress."""
    if not projects:
        console.print("[yellow]No projects found.[/yellow]")
        return

    table = Table(title="Projects", header_style="bold blue", border_style="cyan")
    table.add_column("Title", style="bold white", width=20)
    table.add_column("Description", style="italic dim", width=30)
    table.add_column("Due Date", style="yellow", justify="center", width=12)
    if users_map is not None:
        table.add_column("Owner", style="green", width=25)
    table.add_column("Progress", justify="center", width=15)

    for p in projects:
        completed = sum(1 for t in p.tasks if t.status == Task.STATUS_COMPLETED)
        total = len(p.tasks)
        
        if total == 0:
            progress_str = "[dim]No tasks[/dim]"
        else:
            pct = (completed / total) * 100
            color = "green" if pct == 100 else ("yellow" if pct >= 50 else "red")
            progress_str = f"[{color}]{completed}/{total} ({pct:.0f}%)[/{color}]"

        row_args = [p.title, p.description or "-", p.due_date]
        if users_map is not None:
            owner_email = users_map.get(p.title.lower(), "Unassigned")
            row_args.append(owner_email)
        row_args.append(progress_str)
        
        table.add_row(*row_args)

    console.print(table)

def print_tasks_table(project: Project):
    """Renders a project's tasks in a Rich Table."""
    tasks = project.tasks
    if not tasks:
        console.print(f"[yellow]No tasks found in project '{project.title}'.[/yellow]")
        return

    table = Table(title=f"Tasks for Project: {project.title}", header_style="bold cyan", border_style="cyan")
    table.add_column("Status", justify="center", width=8)
    table.add_column("Title", style="bold white", width=35)
    table.add_column("Assignee", style="green", width=30)

    for task in tasks:
        status_symbol = "[bold green]✓ Done[/bold green]" if task.status == Task.STATUS_COMPLETED else "[bold red]✗ Pending[/bold red]"
        assignee = task.assigned_to or "[dim]Unassigned[/dim]"
        table.add_row(status_symbol, task.title, assignee)

    console.print(table)

def print_project_ai_summary(project_title: str, summary_text: str):
    """Renders the generated AI project summary in a structured Panel."""
    panel = Panel(
        summary_text,
        title=f"[bold green]AI Project Analysis: {project_title}[/bold green]",
        border_style="green",
        expand=False
    )
    console.print(panel)
