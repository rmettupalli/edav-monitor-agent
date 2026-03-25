from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:  # pragma: no cover - optional dependency
    from azure.mgmt.resourcegraph import ResourceGraphClient
    from azure.mgmt.resourcegraph.models import QueryRequest
except ImportError:  # pragma: no cover
    ResourceGraphClient = None  # type: ignore[assignment]
    QueryRequest = None  # type: ignore[assignment]


@dataclass(slots=True)
class ResourceGraphQuery:
    subscriptions: list[str]
    query: str


class NullResourceGraphQueryClient:
    async def query(self, resource_query: ResourceGraphQuery) -> list[dict[str, Any]]:
        return []


class AzureResourceGraphQueryClient:
    def __init__(self, credential: Any | None) -> None:
        self._credential = credential

    async def query(self, resource_query: ResourceGraphQuery) -> list[dict[str, Any]]:
        if ResourceGraphClient is None or QueryRequest is None or self._credential is None:
            return []

        client = ResourceGraphClient(self._credential)
        request = QueryRequest(subscriptions=resource_query.subscriptions, query=resource_query.query)
        response = client.resources(request)
        rows = getattr(response, "data", None)
        if isinstance(rows, list):
            return [dict(item) for item in rows]
        return []
