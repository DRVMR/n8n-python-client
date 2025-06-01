"""Pydantic models for n8n executions."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ExecutionData(BaseModel):
    """Data from a workflow execution."""
    result_data: Optional[Dict[str, Any]] = Field(alias="resultData", default=None)
    execution_data: Optional[Dict[str, Any]] = Field(alias="executionData", default=None)

    class Config:
        populate_by_name = True


class Execution(BaseModel):
    """n8n execution record."""
    id: str
    finished: bool = False
    mode: Literal["manual", "trigger", "webhook", "internal", "retry"] = "manual"
    retry_of: Optional[str] = Field(alias="retryOf", default=None)
    retry_success_id: Optional[str] = Field(alias="retrySuccessId", default=None)
    started_at: Optional[datetime] = Field(alias="startedAt", default=None)
    stopped_at: Optional[datetime] = Field(alias="stoppedAt", default=None)
    workflow_id: Optional[str] = Field(alias="workflowId", default=None)
    workflow_name: Optional[str] = None
    status: Literal["success", "error", "running", "waiting", "canceled"] = "running"
    data: Optional[ExecutionData] = None

    class Config:
        populate_by_name = True

    @property
    def duration_seconds(self) -> Optional[float]:
        """Duration of the execution in seconds."""
        if self.started_at and self.stopped_at:
            return (self.stopped_at - self.started_at).total_seconds()
        return None

    def __repr__(self) -> str:
        return f"<Execution id={self.id} status={self.status} workflow={self.workflow_id}>"


class ExecutionList(BaseModel):
    """Paginated list of executions."""
    data: List[Execution]
    next_cursor: Optional[str] = Field(alias="nextCursor", default=None)

    class Config:
        populate_by_name = True
