# 🔧 n8n Python Client

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI](https://img.shields.io/badge/PyPI-n8n--python--client-orange)](https://pypi.org/)

Full-featured **Python SDK and CLI** for the [n8n](https://n8n.io/) automation platform. Complete API coverage with Pydantic models, async-first design, and a powerful `n8n-cli` tool for terminal-based management.

---

## ✨ Features

- 🔄 **Full workflow CRUD** — create, read, update, delete, activate/deactivate
- 📋 **Execution management** — list, filter, inspect, delete executions
- 🔑 **Credentials API** — list credentials and schemas
- 🪝 **Webhook triggers** — fire webhooks programmatically with any HTTP method
- 🏗️ **Pydantic models** — fully typed request/response models
- ⚡ **Async-first** — built on `httpx` with full `async/await` support
- 💻 **CLI tool** — `n8n-cli` for terminal management

---

## 📦 Installation

```bash
pip install n8n-python-client

# Or from source
git clone https://github.com/DRVMR/n8n-python-client.git
cd n8n-python-client
pip install -e .
```

---

## 🚀 SDK Usage

```python
import asyncio
from n8n_client import N8nClient

async def main():
    async with N8nClient(
        base_url="http://localhost:5678",
        api_key="your-n8n-api-key",
    ) as client:
        # List workflows
        result = await client.workflows.list(limit=50)
        for wf in result.data:
            print(f"{wf.id}: {wf.name} ({'active' if wf.active else 'inactive'})")

        # Get a specific workflow
        wf = await client.workflows.get("12")

        # Activate a workflow
        wf = await client.workflows.activate("12")

        # Trigger a webhook
        resp = await client.webhooks.trigger(
            "my-workflow-webhook",
            payload={"user_id": 123, "action": "process"}
        )

        # List recent executions
        execs = await client.executions.list(limit=10, status="error")
        for ex in execs.data:
            print(f"  Failed: {ex.id} ({ex.duration_seconds:.1f}s)")

asyncio.run(main())
```

---

## 💻 CLI Usage

```bash
# Set environment variables
export N8N_BASE_URL=http://localhost:5678
export N8N_API_KEY=your-api-key

# List all workflows
n8n-cli workflows list

# List only active workflows
n8n-cli workflows list --active

# Get workflow details
n8n-cli workflows get 12

# Activate / deactivate
n8n-cli workflows activate 12
n8n-cli workflows deactivate 12

# Delete a workflow (asks for confirmation)
n8n-cli workflows delete 12

# List executions
n8n-cli executions list --limit 20
n8n-cli executions list --workflow 12 --status error

# Trigger a webhook
n8n-cli run my-webhook-path --data '{"key": "value"}'

# Instance stats
n8n-cli stats
```

---

## 📚 API Reference

### `N8nClient`

```python
N8nClient(
    base_url: str,          # n8n URL
    api_key: str,           # API key from Settings → API
    timeout: float = 30.0,  # Request timeout
    verify_ssl: bool = True, # SSL verification
)
```

### `client.workflows`

| Method | Description |
|--------|-------------|
| `.list(limit, cursor, active, tags)` | List workflows |
| `.get(workflow_id)` | Get by ID |
| `.create(data)` | Create new workflow |
| `.update(workflow_id, data)` | Update workflow |
| `.delete(workflow_id)` | Delete workflow |
| `.activate(workflow_id)` | Activate |
| `.deactivate(workflow_id)` | Deactivate |
| `.get_all_active()` | Get all active |

### `client.executions`

| Method | Description |
|--------|-------------|
| `.list(workflow_id, status, limit)` | List executions |
| `.get(execution_id)` | Get by ID |
| `.delete(execution_id)` | Delete record |
| `.get_recent(n)` | Latest N executions |
| `.get_failed()` | All failed executions |

### `client.webhooks`

| Method | Description |
|--------|-------------|
| `.trigger(path, method, payload)` | Trigger webhook |
| `.trigger_test(path, payload)` | Trigger test webhook |

---

## 🏗️ Architecture

```
n8n_client/
├── client.py           # Main N8nClient — the entry point
├── api/
│   ├── workflows.py    # Workflow CRUD
│   ├── executions.py   # Execution management
│   ├── credentials.py  # Credential listing
│   └── webhooks.py     # Webhook triggers
├── models/
│   ├── workflow.py     # Workflow Pydantic models
│   └── execution.py    # Execution Pydantic models
├── exceptions.py       # Custom exception hierarchy
└── utils.py            # Helpers

cli/
└── main.py             # Click CLI (n8n-cli)

examples/
├── basic_usage.py
├── batch_operations.py
└── workflow_monitor.py
```

---

## 🔧 Examples

### Bulk activate workflows

```python
# Activate all workflows tagged "production"
workflows = await client.workflows.list(tags=["production"])
for wf in workflows.data:
    if not wf.active:
        await client.workflows.activate(wf.id)
```

### Monitor for failures

```python
# Check for new failed executions every 60 seconds
failed = await client.executions.get_failed(workflow_id="5")
for ex in failed:
    print(f"ALERT: Execution {ex.id} failed!")
```

---

## 📄 License

MIT © 2025 DRVMR
