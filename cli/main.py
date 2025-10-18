"""n8n CLI tool — manage n8n from the command line."""
from __future__ import annotations

import asyncio
import json
import os
from typing import Optional

import click

from n8n_client.client import N8nClient
from n8n_client.exceptions import N8nError
from n8n_client.utils import format_duration


def get_client() -> N8nClient:
    """Create N8nClient from environment variables."""
    base_url = os.environ.get("N8N_BASE_URL", "http://localhost:5678")
    api_key = os.environ.get("N8N_API_KEY", "")
    if not api_key:
        raise click.ClickException(
            "N8N_API_KEY environment variable not set.\n"
            "Get your API key from: n8n Settings → API → Create API Key"
        )
    return N8nClient(base_url=base_url, api_key=api_key)


def run_async(coro):
    """Run an async coroutine in a Click command."""
    return asyncio.run(coro)


@click.group()
@click.version_option("1.0.0")
def cli():
    """n8n CLI — manage your n8n workflows from the terminal.

    \b
    Environment variables:
      N8N_BASE_URL   n8n instance URL (default: http://localhost:5678)
      N8N_API_KEY    Your n8n API key (required)

    \b
    Examples:
      n8n-cli workflows list
      n8n-cli workflows get <id>
      n8n-cli executions list --workflow <id>
      n8n-cli run <workflow-id>
    """
    pass


# ── Workflows ──────────────────────────────────────────────────────────────────

@cli.group()
def workflows():
    """Manage n8n workflows."""
    pass


@workflows.command("list")
@click.option("--active", is_flag=True, help="Show only active workflows")
@click.option("--json", "output_json", is_flag=True, help="Output raw JSON")
@click.option("--limit", default=50, show_default=True, help="Max results")
def workflows_list(active: bool, output_json: bool, limit: int):
    """List all workflows."""
    async def _run():
        async with get_client() as client:
            result = await client.workflows.list(
                limit=limit,
                active=active if active else None,
            )
            if output_json:
                click.echo(json.dumps([w.model_dump() for w in result.data], indent=2, default=str))
                return

            if not result.data:
                click.echo("No workflows found.")
                return

            click.echo(f"\n{'ID':<12} {'STATUS':<8} {'NAME'}")
            click.echo("-" * 60)
            for wf in result.data:
                status = "🟢 ON " if wf.active else "⚫ OFF"
                click.echo(f"{wf.id:<12} {status:<8} {wf.name}")

            click.echo(f"\n{len(result.data)} workflow(s)")

    run_async(_run())


@workflows.command("get")
@click.argument("workflow_id")
@click.option("--json", "output_json", is_flag=True)
def workflows_get(workflow_id: str, output_json: bool):
    """Get details of a workflow."""
    async def _run():
        async with get_client() as client:
            wf = await client.workflows.get(workflow_id)
            if output_json:
                click.echo(json.dumps(wf.model_dump(), indent=2, default=str))
                return

            click.echo(f"\n📋 Workflow: {wf.name}")
            click.echo(f"   ID:      {wf.id}")
            click.echo(f"   Active:  {'Yes ✅' if wf.active else 'No ❌'}")
            click.echo(f"   Nodes:   {len(wf.nodes)}")
            if wf.updated_at:
                click.echo(f"   Updated: {wf.updated_at.strftime('%Y-%m-%d %H:%M')}")

    run_async(_run())


@workflows.command("activate")
@click.argument("workflow_id")
def workflows_activate(workflow_id: str):
    """Activate a workflow."""
    async def _run():
        async with get_client() as client:
            wf = await client.workflows.activate(workflow_id)
            click.echo(f"✅ Workflow '{wf.name}' activated.")

    run_async(_run())


@workflows.command("deactivate")
@click.argument("workflow_id")
def workflows_deactivate(workflow_id: str):
    """Deactivate a workflow."""
    async def _run():
        async with get_client() as client:
            wf = await client.workflows.deactivate(workflow_id)
            click.echo(f"⛔ Workflow '{wf.name}' deactivated.")

    run_async(_run())


@workflows.command("delete")
@click.argument("workflow_id")
@click.confirmation_option(prompt="Are you sure you want to delete this workflow?")
def workflows_delete(workflow_id: str):
    """Delete a workflow."""
    async def _run():
        async with get_client() as client:
            await client.workflows.delete(workflow_id)
            click.echo(f"🗑️ Workflow {workflow_id} deleted.")

    run_async(_run())


# ── Executions ─────────────────────────────────────────────────────────────────

@cli.group()
def executions():
    """View workflow executions."""
    pass


@executions.command("list")
@click.option("--workflow", "workflow_id", help="Filter by workflow ID")
@click.option("--status", type=click.Choice(["success", "error", "waiting"]))
@click.option("--limit", default=20, show_default=True)
@click.option("--json", "output_json", is_flag=True)
def executions_list(workflow_id, status, limit, output_json):
    """List executions."""
    async def _run():
        async with get_client() as client:
            result = await client.executions.list(
                workflow_id=workflow_id,
                status=status,
                limit=limit,
            )
            if output_json:
                click.echo(json.dumps([e.model_dump() for e in result.data], indent=2, default=str))
                return

            click.echo(f"\n{'ID':<12} {'STATUS':<10} {'DURATION':<12} {'STARTED'}")
            click.echo("-" * 60)
            for ex in result.data:
                status_icon = {"success": "✅", "error": "❌", "running": "🔄", "waiting": "⏳"}.get(ex.status, "?")
                started = ex.started_at.strftime("%Y-%m-%d %H:%M") if ex.started_at else "N/A"
                duration = format_duration(ex.duration_seconds)
                click.echo(f"{ex.id:<12} {status_icon} {ex.status:<8} {duration:<12} {started}")

    run_async(_run())


# ── Webhooks ───────────────────────────────────────────────────────────────────

@cli.command("run")
@click.argument("webhook_path")
@click.option("--data", help="JSON payload string")
@click.option("--method", default="POST", show_default=True)
def run_webhook(webhook_path: str, data: Optional[str], method: str):
    """Trigger a webhook by path."""
    async def _run():
        payload = json.loads(data) if data else {}
        async with get_client() as client:
            resp = await client.webhooks.trigger(webhook_path, method=method, payload=payload)
            click.echo(json.dumps(resp, indent=2, default=str))

    run_async(_run())


# ── Stats ──────────────────────────────────────────────────────────────────────

@cli.command("stats")
def stats():
    """Show n8n instance statistics."""
    async def _run():
        async with get_client() as client:
            s = await client.get_stats()
            click.echo("\n📊 n8n Instance Statistics")
            click.echo(f"   URL:         {s['base_url']}")
            click.echo(f"   Total:       {s['total_workflows']} workflows")
            click.echo(f"   Active:      {s['active_workflows']}")
            click.echo(f"   Inactive:    {s['inactive_workflows']}")

    run_async(_run())


if __name__ == "__main__":
    cli()
