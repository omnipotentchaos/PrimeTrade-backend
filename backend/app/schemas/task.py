"""
PrimeTrade Backend - Task Schemas

Pydantic v2 models for task CRUD validation and response serialisation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
import bleach


# ── Request Schemas ──────────────────────────────────────────────

class TaskCreateRequest(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=2000, description="Task description")
    priority: str = Field("medium", description="Priority: low, medium, high, critical")
    status: str = Field("todo", description="Status: todo, in_progress, done, archived")
    due_date: Optional[datetime] = Field(None, description="Due date (ISO 8601)")

    @field_validator("title")
    @classmethod
    def sanitize_title(cls, v: str) -> str:
        return bleach.clean(v.strip())

    @field_validator("description")
    @classmethod
    def sanitize_description(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return bleach.clean(v.strip())
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str) -> str:
        allowed = {"low", "medium", "high", "critical"}
        if v.lower() not in allowed:
            raise ValueError(f"Priority must be one of: {', '.join(allowed)}")
        return v.lower()

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        allowed = {"todo", "in_progress", "done", "archived"}
        if v.lower() not in allowed:
            raise ValueError(f"Status must be one of: {', '.join(allowed)}")
        return v.lower()


class TaskUpdateRequest(BaseModel):
    """Schema for updating an existing task (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    priority: Optional[str] = None
    status: Optional[str] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def sanitize_title(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return bleach.clean(v.strip())
        return v

    @field_validator("description")
    @classmethod
    def sanitize_description(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return bleach.clean(v.strip())
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            allowed = {"low", "medium", "high", "critical"}
            if v.lower() not in allowed:
                raise ValueError(f"Priority must be one of: {', '.join(allowed)}")
            return v.lower()
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            allowed = {"todo", "in_progress", "done", "archived"}
            if v.lower() not in allowed:
                raise ValueError(f"Status must be one of: {', '.join(allowed)}")
            return v.lower()
        return v


# ── Response Schemas ─────────────────────────────────────────────

class TaskResponse(BaseModel):
    """Single task response."""
    id: str
    title: str
    description: Optional[str] = None
    priority: str
    status: str
    is_completed: bool
    due_date: Optional[datetime] = None
    owner_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Paginated task list response."""
    tasks: List[TaskResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
