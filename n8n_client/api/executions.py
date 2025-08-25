"""Execution management API."""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

import httpx

from n8n_client.exceptions import N8nAPIError, N8nNotFoundError
from n8n_client.models.execution import Execution, ExecutionList


class ExecutionsAPI:
    """API methods for execution management."""

    def __init__(self, client: httpx.AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    def _url(self, path: str) -> str:
        return f"{self._base_url}/api/v1{path}"

    async def list(
        self,
        workflow_id: Optional[str] = None,
        status: Optional[Literal["success", "error", "waiting"]] = None,
        limit: int = 20,
        cursor: Optional[str] = None,
        include_data: bool = False,
    ) -> ExecutionList:
        """List executions with optional filters."""
        params: Dict[str, Any] = {"limit": limit}
        if workflow_id:
            params["workflowId"] = workflow_id
        if status:
            params["status"] = status
        if cursor:
            params["cursor"] = cursor
        if include_data:
            params["includeData"] = "true"

        resp = await self._client.get(self._url("/executions"), params=params)
        self._raise_for_status(resp)
        return ExecutionList.model_validate(resp.json())

    async def get(self, execution_id: str, include_data: bool = True) -> Execution:
        """Get a specific execution by ID."""
        params = {"includeData": "true"} if include_data else {}
        resp = await self._client.get(
            self._url(f"/executions/{execution_id}"),
            params=params,
        )
        if resp.status_code == 404:
            raise N8nNotFoundError(f"Execution {execution_id!r} not found")
        self._raise_for_status(resp)
        return Execution.model_validate(resp.json())

    async def delete(self, execution_id: str) -> bool:
        """Delete an execution record."""
        resp = await self._client.delete(self._url(f"/executions/{execution_id}"))
        if resp.status_code == 404:
            raise N8nNotFoundError(f"Execution {execution_id!r} not found")
        self._raise_for_status(resp)
        return True

    async def get_recent(
        self,
        workflow_id: Optional[str] = None,
        n: int = 10,
    ) -> List[Execution]:
        """Get the most recent executions."""
        result = await self.list(workflow_id=workflow_id, limit=n)
        return result.data

    async def get_failed(self, workflow_id: Optional[str] = None) -> List[Execution]:
        """Get all failed executions."""
        result = await self.list(workflow_id=workflow_id, status="error", limit=50)
        return result.data

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("message", resp.text)
            except Exception:
                detail = resp.text
            raise N8nAPIError(detail, status_code=resp.status_code, response_body=resp.text)
