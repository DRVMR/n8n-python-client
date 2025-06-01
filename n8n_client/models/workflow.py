"""Pydantic models for n8n workflows."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class WorkflowNode(BaseModel):
    """A single node in a workflow."""
    id: str
    name: str
    type: str
    type_version: float = Field(alias="typeVersion", default=1.0)
    position: List[int] = Field(default_factory=lambda: [0, 0])
    parameters: Dict[str, Any] = Field(default_factory=dict)
    credentials: Optional[Dict[str, Any]] = None
    disabled: bool = False

    class Config:
        populate_by_name = True


class WorkflowConnection(BaseModel):
    """Connection between two nodes."""
    node: str
    type: str = "main"
    index: int = 0


class WorkflowSettings(BaseModel):
    """Workflow execution settings."""
    execution_order: str = Field(alias="executionOrder", default="v1")
    save_manual_executions: bool = Field(alias="saveManualExecutions", default=True)
    caller_policy: str = Field(alias="callerPolicy", default="workflowsFromSameOwner")

    class Config:
        populate_by_name = True


class Workflow(BaseModel):
    """n8n Workflow model."""
    id: Optional[str] = None
    name: str
    active: bool = False
    nodes: List[WorkflowNode] = Field(default_factory=list)
    connections: Dict[str, Any] = Field(default_factory=dict)
    settings: WorkflowSettings = Field(default_factory=WorkflowSettings)
    static_data: Optional[Dict[str, Any]] = Field(alias="staticData", default=None)
    tags: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: Optional[datetime] = Field(alias="createdAt", default=None)
    updated_at: Optional[datetime] = Field(alias="updatedAt", default=None)

    class Config:
        populate_by_name = True

    def __repr__(self) -> str:
        return f"<Workflow id={self.id} name={self.name!r} active={self.active}>"


class WorkflowList(BaseModel):
    """Paginated list of workflows."""
    data: List[Workflow]
    next_cursor: Optional[str] = Field(alias="nextCursor", default=None)

    class Config:
        populate_by_name = True
