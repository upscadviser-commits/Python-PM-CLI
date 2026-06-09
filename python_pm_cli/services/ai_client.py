import os
from typing import Optional
from python_pm_cli.models.project import Project
from python_pm_cli.models.task import Task

class AIClient:
    """Service client for generating project summaries and risk notes via Gemini or local fallback heuristics."""

    def __init__(self, api_key: Optional[str] = None):
        # Allow passing the key explicitly, or fetching from environment variable GEMINI_API_KEY
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                from google import genai
                # Initialize Google GenAI client
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                # Keep client as None, we will use local fallback
                self.client = None

    def generate_project_summary(self, project: Project) -> str:
        """Generates a summary, risk analysis, and next steps suggestion for a project."""
        
        # Prepare structured input data
        total_tasks = len(project.tasks)
        completed_tasks = sum(1 for t in project.tasks if t.status == Task.STATUS_COMPLETED)
        pending_tasks = total_tasks - completed_tasks
        
        unassigned_tasks = [t.title for t in project.tasks if not t.assigned_to]
        pending_titles = [t.title for t in project.tasks if t.status == Task.STATUS_PENDING]
        completed_titles = [t.title for t in project.tasks if t.status == Task.STATUS_COMPLETED]
        
        prompt = (
            f"Please generate a project status summary, risk assessment, and recommended next steps based on this data:\n"
            f"Project: {project.title}\n"
            f"Description: {project.description}\n"
            f"Due Date: {project.due_date}\n"
            f"Tasks Summary: {completed_tasks} completed, {pending_tasks} pending, out of {total_tasks} total tasks.\n"
            f"Completed Tasks: {', '.join(completed_titles) if completed_titles else 'None'}\n"
            f"Pending Tasks: {', '.join(pending_titles) if pending_titles else 'None'}\n"
            f"Unassigned Tasks: {', '.join(unassigned_tasks) if unassigned_tasks else 'None'}\n\n"
            f"Provide a concise summary block (under 10 lines) with sections: [Status Summary], [Risk Analysis], and [Suggested Next Steps]."
        )

        # Attempt to use the Gemini API client if initialized
        if self.client:
            try:
                # Use standard recommended model
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                # Log or print warning and fall through to fallback
                pass

        # Fallback offline rule-based summary generation
        return self._generate_local_fallback_summary(project, completed_tasks, pending_tasks, unassigned_tasks)

    def _generate_local_fallback_summary(self, project: Project, completed: int, pending: int, unassigned: list) -> str:
        """Fallback heuristics to generate a clean summary when the AI service is offline or unconfigured."""
        total = len(project.tasks)
        
        # Determine status
        if total == 0:
            status = "No tasks have been added to this project yet."
            risk = "HIGH: The project has no defined tasks or milestones."
            next_steps = "- Define and add tasks to this project using the 'add-task' command."
        else:
            completion_rate = (completed / total) * 100
            status = f"Project is {completion_rate:.1f}% complete. ({completed}/{total} tasks finished)."
            
            # Risk heuristics
            risks = []
            if unassigned:
                risks.append(f"MEDIUM: There are {len(unassigned)} unassigned tasks (e.g., {', '.join(unassigned[:2])}).")
            if completion_rate < 50:
                risks.append("MEDIUM: Less than half of the project tasks are completed.")
            if not risks:
                risks.append("LOW: Tasks are fully assigned and completion rate is high.")
            risk = "\n".join(f"- {r}" for r in risks)

            # Next steps heuristics
            steps = []
            if unassigned:
                steps.append(f"Assign unassigned tasks ({', '.join(unassigned[:2])}) to team members.")
            for t in project.tasks:
                if t.status == Task.STATUS_PENDING and t.assigned_to:
                    steps.append(f"Work on pending task '{t.title}' assigned to {t.assigned_to}.")
                    break
            if not steps:
                steps.append("All current tasks completed. Define new project milestones.")
            next_steps = "\n".join(f"- {s}" for s in steps)

        summary_text = (
            f"[AI Service Offline/Not Configured - Showing Heuristic Summary]\n\n"
            f"[Status Summary]\n"
            f"Project '{project.title}': {project.description}\n"
            f"Due date: {project.due_date}\n"
            f"Progress: {status}\n\n"
            f"[Risk Analysis]\n"
            f"{risk}\n\n"
            f"[Suggested Next Steps]\n"
            f"{next_steps}"
        )
        return summary_text
