"""Workflow CRUD operations."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx

from n8n_client.exceptions import N8nAPIError, N8nNotFoundError
from n8n_client.models.workflow import Workflow, WorkflowList


class WorkflowsAPI:
    """API methods for workflow management."""

    def __init__(self, client: httpx.AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    def _url(self, path: str) -> str:
        return f"{self._base_url}/api/v1{path}"

    async def list(
        self,
        limit: int = 100,
        cursor: Optional[str] = None,
        active: Optional[bool] = None,
        tags: Optional[List[str]] = None,
    ) -> WorkflowList:
        """List all workflows with optional filters."""
        params: Dict[str, Any] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        if active is not None:
            params["active"] = str(active).lower()
        if tags:
            params["tags"] = ",".join(tags)

        resp = await self._client.get(self._url("/workflows"), params=params)
        self._raise_for_status(resp)
        return WorkflowList.model_validate(resp.json())

    async def get(self, workflow_id: str) -> Workflow:
        """Get a workflow by ID."""
        resp = await self._client.get(self._url(f"/workflows/{workflow_id}"))
        if resp.status_code == 404:
            raise N8nNotFoundError(f"Workflow {workflow_id!r} not found")
        self._raise_for_status(resp)
        return Workflow.model_validate(resp.json())

    async def create(self, workflow: Dict[str, Any]) -> Workflow:
        """Create a new workflow."""
        resp = await self._client.post(self._url("/workflows"), json=workflow)
        self._raise_for_status(resp)
        return Workflow.model_validate(resp.json())

    async def update(self, workflow_id: str, data: Dict[str, Any]) -> Workflow:
        """Update an existing workflow."""
        resp = await self._client.put(self._url(f"/workflows/{workflow_id}"), json=data)
        if resp.status_code == 404:
            raise N8nNotFoundError(f"Workflow {workflow_id!r} not found")
        self._raise_for_status(resp)
        return Workflow.model_validate(resp.json())

    async def delete(self, workflow_id: str) -> bool:
        """Delete a workflow. Returns True on success."""
        resp = await self._client.delete(self._url(f"/workflows/{workflow_id}"))
        if resp.status_code == 404:
            raise N8nNotFoundError(f"Workflow {workflow_id!r} not found")
        self._raise_for_status(resp)
        return True

    async def activate(self, workflow_id: str) -> Workflow:
        """Activate a workflow."""
        resp = await self._client.patch(
            self._url(f"/workflows/{workflow_id}/activate")
        )
        self._raise_for_status(resp)
        return Workflow.model_validate(resp.json())

    async def deactivate(self, workflow_id: str) -> Workflow:
        """Deactivate a workflow."""
        resp = await self._client.patch(
            self._url(f"/workflows/{workflow_id}/deactivate")
        )
        self._raise_for_status(resp)
        return Workflow.model_validate(resp.json())

    async def get_all_active(self) -> List[Workflow]:
        """Get all active workflows."""
        result = await self.list(active=True, limit=250)
        return result.data

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("message", resp.text)
            except Exception:
                detail = resp.text
            raise N8nAPIError(detail, status_code=resp.status_code, response_body=resp.text)
