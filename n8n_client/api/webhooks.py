"""Webhook trigger API."""
from __future__ import annotations

from typing import Any, Dict, Optional

import httpx

from n8n_client.exceptions import N8nAPIError


class WebhooksAPI:
    """Trigger n8n webhooks programmatically."""

    def __init__(self, client: httpx.AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    async def trigger(
        self,
        webhook_path: str,
        method: str = "POST",
        payload: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Trigger a webhook by its path.

        Args:
            webhook_path: The webhook path (e.g. 'my-workflow' or full path).
            method: HTTP method (GET, POST, PUT, etc.).
            payload: Request body for POST/PUT.
            headers: Additional headers.
            params: Query string parameters.

        Returns:
            The webhook response as a dictionary.
        """
        url = f"{self._base_url}/webhook/{webhook_path.lstrip('/')}"
        req_headers = {"Content-Type": "application/json"}
        if headers:
            req_headers.update(headers)

        resp = await self._client.request(
            method=method.upper(),
            url=url,
            json=payload,
            headers=req_headers,
            params=params,
        )
        self._raise_for_status(resp)

        try:
            return resp.json()
        except Exception:
            return {"response": resp.text, "status_code": resp.status_code}

    async def trigger_test(
        self,
        webhook_path: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Trigger a test webhook (listens for one request then deactivates)."""
        url = f"{self._base_url}/webhook-test/{webhook_path.lstrip('/')}"
        resp = await self._client.post(url, json=payload or {})
        self._raise_for_status(resp)
        try:
            return resp.json()
        except Exception:
            return {"response": resp.text}

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("message", resp.text)
            except Exception:
                detail = resp.text
            raise N8nAPIError(detail, status_code=resp.status_code, response_body=resp.text)
