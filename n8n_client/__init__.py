"""n8n Python Client SDK."""
from n8n_client.client import N8nClient
from n8n_client.exceptions import N8nAPIError, N8nAuthError, N8nError, N8nNotFoundError

__version__ = "1.0.0"
__all__ = ["N8nClient", "N8nError", "N8nAPIError", "N8nAuthError", "N8nNotFoundError"]
