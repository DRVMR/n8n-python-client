"""Main N8nClient class — the primary interface for the SDK."""
from __future__ import annotations

from typing import Any, Dict, Optional

import httpx

from n8n_client.api.credentials import CredentialsAPI
from n8n_client.api.executions import ExecutionsAPI
from n8n_client.api.webhooks import WebhooksAPI
from n8n_client.api.workflows import WorkflowsAPI
from n8n_client.exceptions import N8nAuthError, N8nConnectionError


class N8nClient:
    """Async Python client for the n8n REST API.

    Usage:
        async with N8nClient(base_url="http://localhost:5678", api_key="your-key") as client:
            workflows = await client.workflows.list()
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: float = 30.0,
        verify_ssl: bool = True,
    ) -> None:
        """Initialize the n8n client.

        Args:
            base_url: n8n instance URL (e.g. 'http://localhost:5678').
            api_key: n8n API key (generated in Settings → API).
            timeout: Request timeout in seconds.
            verify_ssl: Whether to verify SSL certificates.
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self._client: httpx.AsyncClient | None = None

    def _get_headers(self) -> Dict[str, str]:
        return {
            "X-N8N-API-KEY": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                headers=self._get_headers(),
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
        return self._client

    async def __aenter__(self) -> "N8nClient":
        await self._get_client()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    @property
    def workflows(self) -> WorkflowsAPI:
        """Access workflow management endpoints."""
        return WorkflowsAPI(self._client or self._sync_client(), self.base_url)

    @property
    def executions(self) -> ExecutionsAPI:
        """Access execution management endpoints."""
        return ExecutionsAPI(self._client or self._sync_client(), self.base_url)

    @property
    def credentials(self) -> CredentialsAPI:
        """Access credential management endpoints."""
        return CredentialsAPI(self._client or self._sync_client(), self.base_url)

    @property
    def webhooks(self) -> WebhooksAPI:
        """Access webhook trigger endpoints."""
        return WebhooksAPI(self._client or self._sync_client(), self.base_url)

    def _sync_client(self) -> httpx.AsyncClient:
        """Create a client synchronously (fallback)."""
        import asyncio
        loop = asyncio.new_event_loop()
        client = loop.run_until_complete(self._get_client())
        loop.close()
        return client

    async def health_check(self) -> bool:
        """Verify connectivity to n8n."""
        client = await self._get_client()
        try:
            resp = await client.get(f"{self.base_url}/api/v1/workflows", params={"limit": 1})
            return resp.status_code in (200, 401)  # 401 means server is up but key is wrong
        except httpx.ConnectError as e:
            raise N8nConnectionError(f"Cannot connect to n8n at {self.base_url}: {e}") from e

    async def get_stats(self) -> Dict[str, Any]:
        """Get a summary of workflows and executions."""
        client = await self._get_client()

        wf_resp = await client.get(f"{self.base_url}/api/v1/workflows", params={"limit": 250})
        wf_data = wf_resp.json() if wf_resp.status_code == 200 else {}

        workflows = wf_data.get("data", [])
        active = sum(1 for w in workflows if w.get("active"))

        ex_resp = await client.get(f"{self.base_url}/api/v1/executions", params={"limit": 1})
        ex_data = ex_resp.json() if ex_resp.status_code == 200 else {}

        return {
            "total_workflows": len(workflows),
            "active_workflows": active,
            "inactive_workflows": len(workflows) - active,
            "base_url": self.base_url,
        }
