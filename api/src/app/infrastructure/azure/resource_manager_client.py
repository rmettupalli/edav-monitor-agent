from __future__ import annotations

from typing import Any

try:  # pragma: no cover - optional dependency
    from azure.mgmt.compute import ComputeManagementClient
    from azure.mgmt.network import NetworkManagementClient
    from azure.mgmt.resource import ResourceManagementClient
except ImportError:  # pragma: no cover
    ComputeManagementClient = None  # type: ignore[assignment]
    NetworkManagementClient = None  # type: ignore[assignment]
    ResourceManagementClient = None  # type: ignore[assignment]


class NullResourceManagerClient:
    async def list_resource_groups(self, subscription_id: str) -> list[dict[str, Any]]:
        return []

    async def validate_private_endpoint(self, subscription_id: str, resource_group_name: str, name: str) -> dict[str, Any] | None:
        return None

    async def validate_disk(self, subscription_id: str, resource_group_name: str, name: str) -> dict[str, Any] | None:
        return None


class AzureResourceManagerClient:
    def __init__(self, credential: Any | None) -> None:
        self._credential = credential

    async def list_resource_groups(self, subscription_id: str) -> list[dict[str, Any]]:
        if ResourceManagementClient is None or self._credential is None:
            return []
        client = ResourceManagementClient(self._credential, subscription_id=subscription_id)
        resource_groups: list[dict[str, Any]] = []
        for item in client.resource_groups.list():
            resource_groups.append(
                {
                    "name": getattr(item, "name", None),
                    "id": getattr(item, "id", None),
                    "location": getattr(item, "location", None),
                    "tags": getattr(item, "tags", None) or {},
                }
            )
        return sorted(resource_groups, key=lambda item: str(item.get("name") or "").lower())

    async def validate_private_endpoint(self, subscription_id: str, resource_group_name: str, name: str) -> dict[str, Any] | None:
        if NetworkManagementClient is None or self._credential is None:
            return None
        client = NetworkManagementClient(self._credential, subscription_id=subscription_id)
        try:
            resource = client.private_endpoints.get(resource_group_name, name)
        except Exception:  # pragma: no cover - SDK/network failure
            return None
        return resource.as_dict() if hasattr(resource, "as_dict") else None

    async def validate_disk(self, subscription_id: str, resource_group_name: str, name: str) -> dict[str, Any] | None:
        if ComputeManagementClient is None or self._credential is None:
            return None
        client = ComputeManagementClient(self._credential, subscription_id=subscription_id)
        try:
            resource = client.disks.get(resource_group_name, name)
        except Exception:  # pragma: no cover - SDK/network failure
            return None
        return resource.as_dict() if hasattr(resource, "as_dict") else None
