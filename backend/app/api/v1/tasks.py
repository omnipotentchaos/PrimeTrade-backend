"""
PrimeTrade Backend - Tasks API Routes (v1)

CRUD endpoints for task management with ownership enforcement.

Endpoints:
    POST   /          — Create a new task
    GET    /          — List tasks (paginated, filterable)
    GET    /{task_id} — Get a single task
    PUT    /{task_id} — Update a task
    DELETE /{task_id} — Delete a task
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.task import (
    TaskCreateRequest,
    TaskUpdateRequest,
    TaskResponse,
    TaskListResponse,
)
from app.schemas.user import MessageResponse
from app.services.task import (
    create_task,
    get_tasks,
    get_task_by_id,
    update_task,
    delete_task,
)
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a task assigned to the authenticated user.",
)
async def create_task_endpoint(
    payload: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = create_task(db, payload, current_user)
    return TaskResponse.model_validate(task)


@router.get(
    "/",
    response_model=TaskListResponse,
    summary="List tasks",
    description="Returns paginated tasks. Regular users see only their own tasks; admins see all.",
)
async def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=50, description="Items per page"),
    status: str = Query(None, description="Filter by status"),
    priority: str = Query(None, description="Filter by priority"),
    search: str = Query(None, description="Search in title"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = get_tasks(db, current_user, page, per_page, status, priority, search)
    return TaskListResponse(
        tasks=[TaskResponse.model_validate(t) for t in result["tasks"]],
        total=result["total"],
        page=result["page"],
        per_page=result["per_page"],
        total_pages=result["total_pages"],
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a single task",
)
async def get_task_endpoint(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = get_task_by_id(db, task_id, current_user)
    return TaskResponse.model_validate(task)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
)
async def update_task_endpoint(
    task_id: str,
    payload: TaskUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = update_task(db, task_id, payload, current_user)
    return TaskResponse.model_validate(task)


@router.delete(
    "/{task_id}",
    response_model=MessageResponse,
    summary="Delete a task",
)
async def delete_task_endpoint(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_task(db, task_id, current_user)
    return MessageResponse(message="Task deleted successfully")
