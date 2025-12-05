"""Basic usage examples for n8n-python-client."""
from __future__ import annotations

import asyncio
import os

from n8n_client.client import N8nClient


async def main():
    base_url = os.environ.get("N8N_BASE_URL", "http://localhost:5678")
    api_key = os.environ.get("N8N_API_KEY", "your-api-key")

    async with N8nClient(base_url=base_url, api_key=api_key) as client:
        # Health check
        ok = await client.health_check()
        print(f"n8n is {'reachable' if ok else 'unreachable'}")

        # List all workflows
        workflows = await client.workflows.list(limit=10)
        print(f"\nFound {len(workflows.data)} workflows:")
        for wf in workflows.data:
            print(f"  [{wf.id}] {wf.name} - {'ACTIVE' if wf.active else 'inactive'}")

        # Get stats
        stats = await client.get_stats()
        print(f"\nStats: {stats['active_workflows']} active / {stats['total_workflows']} total")

        # List recent executions
        executions = await client.executions.list(limit=5)
        print(f"\nLast {len(executions.data)} executions:")
        for ex in executions.data:
            print(f"  [{ex.id}] {ex.status} - {ex.workflow_id}")

        # Trigger a webhook
        try:
            resp = await client.webhooks.trigger(
                "my-webhook-path",
                payload={"message": "hello from n8n-python-client"}
            )
            print(f"\nWebhook triggered: {resp}")
        except Exception as e:
            print(f"Webhook error (expected if not configured): {e}")


if __name__ == "__main__":
    asyncio.run(main())
