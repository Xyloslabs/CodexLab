from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .store import load_tasks, next_task_id, save_tasks


def list_tasks(
    status: str | None = None,
    q: str | None = None,
    completed: bool | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    """Return task records, optionally filtered by status and search text."""
    tasks = load_tasks()
    filtered: list[dict[str, Any]] = []

    status_value = status.value if hasattr(status, "value") else status
    if status_value is None and completed is not None:
        status_value = "done" if completed else "open"
    query = (q or search).lower() if (q or search) else None

    for task in tasks:
        if status_value and task["status"] != status_value:
            continue

        if query:
            haystack = f"{task['title']} {task['description']}".lower()
            if query not in haystack:
                continue

        filtered.append(task)

    return filtered


def get_task(task_id: int) -> dict[str, Any] | None:
    """Find a single task by ID."""
    tasks = load_tasks()
    return next((task for task in tasks if task["id"] == task_id), None)


def create_task(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new task and persist it."""
    tasks = load_tasks()
    task = {
        "id": next_task_id(tasks),
        "title": payload["title"],
        "description": payload["description"],
        "status": "open",
        "priority": payload["priority"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def complete_task(task_id: int) -> dict[str, Any] | None:
    """Mark a task as completed."""
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "done"
            task["completed_at"] = datetime.now(timezone.utc).isoformat()
            save_tasks(tasks)
            return task

    return None


def update_task(task_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
    """Update a task's fields and persist the change."""
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            for field in ("title", "description", "priority"):
                if payload.get(field) is not None:
                    value = payload[field]
                    task[field] = value.value if hasattr(value, "value") else value

            if payload.get("completed") is not None:
                if payload["completed"]:
                    task["status"] = "done"
                    task["completed_at"] = datetime.now(timezone.utc).isoformat()
                else:
                    task["status"] = "open"
                    task["completed_at"] = None

            save_tasks(tasks)
            return task

    return None
