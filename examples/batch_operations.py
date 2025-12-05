"""Batch operations example — activate/deactivate multiple workflows."""
from __future__ import annotations

import asyncio
import os

from n8n_client.client import N8nClient
from n8n_client.exceptions import N8nError


async def activate_all_with_tag(tag: str):
    """Activate all workflows that have a specific tag."""
    async with N8nClient(
        base_url=os.environ.get("N8N_BASE_URL", "http://localhost:5678"),
        api_key=os.environ.get("N8N_API_KEY", "your-key"),
    ) as client:
        result = await client.workflows.list(tags=[tag], limit=250)
        inactive = [wf for wf in result.data if not wf.active]

        print(f"Found {len(inactive)} inactive workflows with tag '{tag}'")

        for wf in inactive:
            try:
                await client.workflows.activate(wf.id)
                print(f"  ✅ Activated: {wf.name}")
            except N8nError as e:
                print(f"  ❌ Failed: {wf.name}: {e}")


async def cleanup_old_executions(workflow_id: str, max_to_delete: int = 100):
    """Delete old failed executions for a workflow."""
    async with N8nClient(
        base_url=os.environ.get("N8N_BASE_URL", "http://localhost:5678"),
        api_key=os.environ.get("N8N_API_KEY", "your-key"),
    ) as client:
        failed = await client.executions.get_failed(workflow_id)
        print(f"Found {len(failed)} failed executions")

        deleted = 0
        for ex in failed[:max_to_delete]:
            await client.executions.delete(ex.id)
            deleted += 1

        print(f"Deleted {deleted} executions")


if __name__ == "__main__":
    asyncio.run(activate_all_with_tag("production"))
