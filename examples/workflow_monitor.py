"""Workflow monitor — poll for failed executions and alert."""
from __future__ import annotations

import asyncio
import os
from datetime import datetime


async def monitor(poll_interval_seconds: int = 60):
    """Monitor active workflows for failures."""
    from n8n_client.client import N8nClient

    base_url = os.environ.get("N8N_BASE_URL", "http://localhost:5678")
    api_key = os.environ.get("N8N_API_KEY", "your-key")

    print(f"🔍 Starting workflow monitor (interval: {poll_interval_seconds}s)")
    seen_failed = set()

    async with N8nClient(base_url=base_url, api_key=api_key) as client:
        while True:
            try:
                failed = await client.executions.get_failed()
                new_failures = [ex for ex in failed if ex.id not in seen_failed]

                for ex in new_failures:
                    seen_failed.add(ex.id)
                    print(
                        f"[{datetime.now().strftime('%H:%M:%S')}] ❌ FAILED "
                        f"execution {ex.id} (workflow: {ex.workflow_id})"
                    )
                    # In a real scenario, send a Telegram alert here

                if not new_failures:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ No new failures")

            except Exception as e:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ Monitor error: {e}")

            await asyncio.sleep(poll_interval_seconds)


if __name__ == "__main__":
    asyncio.run(monitor(30))
