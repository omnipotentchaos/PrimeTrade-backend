"""
PrimeTrade Backend - Task Service

Business logic for task CRUD operations with ownership enforcement.
"""

import logging
import math
from sqlalchemy.orm import Session

from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User, UserRole
from app.schemas.task import TaskCreateRequest, TaskUpdateRequest
from app.utils.exceptions import NotFoundException, ForbiddenException

logger = logging.getLogger(__name__)


def create_task(db: Session, payload: TaskCreateRequest, owner: User) -> Task:
    """Create a new task owned by the authenticated user."""
    task = Task(
        title=payload.title,
        description=payload.description,
        priority=TaskPriority(payload.priority),
        status=TaskStatus(payload.status),
        due_date=payload.due_date,
        owner_id=owner.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    logger.info(f"Task created: '{task.title}' by {owner.username}")
    return task


def get_tasks(
    db: Session,
    user: User,
    page: int = 1,
    per_page: int = 10,
    status: str = None,
    priority: str = None,
    search: str = None,
) -> dict:
    """
    List tasks for the current user (paginated).
    Admins can see all tasks.
    """
    query = db.query(Task)

    # Regular users only see their own tasks
    if user.role != UserRole.ADMIN:
        query = query.filter(Task.owner_id == user.id)

    # Filters
    if status:
        query = query.filter(Task.status == TaskStatus(status))
    if priority:
        query = query.filter(Task.priority == TaskPriority(priority))
    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    # Count total
    total = query.count()
    total_pages = max(1, math.ceil(total / per_page))

    # Paginate
    tasks = (
        query.order_by(Task.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return {
        "tasks": tasks,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def get_task_by_id(db: Session, task_id: str, user: User) -> Task:
    """Get a single task by ID (ownership-enforced unless admin)."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise NotFoundException(f"Task with id '{task_id}' not found")

    if user.role != UserRole.ADMIN and task.owner_id != user.id:
        raise ForbiddenException("You do not own this task")

    return task


def update_task(db: Session, task_id: str, payload: TaskUpdateRequest, user: User) -> Task:
    """Update an existing task (ownership-enforced unless admin)."""
    task = get_task_by_id(db, task_id, user)

    update_data = payload.model_dump(exclude_unset=True)

    if "priority" in update_data and update_data["priority"] is not None:
        update_data["priority"] = TaskPriority(update_data["priority"])
    if "status" in update_data and update_data["status"] is not None:
        update_data["status"] = TaskStatus(update_data["status"])

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    logger.info(f"Task updated: '{task.title}' by {user.username}")
    return task


def delete_task(db: Session, task_id: str, user: User) -> None:
    """Delete a task (ownership-enforced unless admin)."""
    task = get_task_by_id(db, task_id, user)
    db.delete(task)
    db.commit()

    logger.info(f"Task deleted: '{task.title}' by {user.username}")
