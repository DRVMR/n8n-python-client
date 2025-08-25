"""Credentials API."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx

from n8n_client.exceptions import N8nAPIError


class CredentialsAPI:
    """API methods for credential management."""

    def __init__(self, client: httpx.AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    def _url(self, path: str) -> str:
        return f"{self._base_url}/api/v1{path}"

    async def list(self) -> List[Dict[str, Any]]:
        """List all credentials (metadata only, no secrets)."""
        resp = await self._client.get(self._url("/credentials"))
        self._raise_for_status(resp)
        data = resp.json()
        return data.get("data", data) if isinstance(data, dict) else data

    async def get_schema(self, credential_type: str) -> Dict[str, Any]:
        """Get the schema for a credential type."""
        resp = await self._client.get(self._url(f"/credentials/schema/{credential_type}"))
        self._raise_for_status(resp)
        return resp.json()

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("message", resp.text)
            except Exception:
                detail = resp.text
            raise N8nAPIError(detail, status_code=resp.status_code, response_body=resp.text)
