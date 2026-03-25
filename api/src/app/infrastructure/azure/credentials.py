from __future__ import annotations

from typing import Any

from app.config.settings import Settings

try:  # pragma: no cover - optional dependency at runtime
    from azure.identity import DefaultAzureCredential
except ImportError:  # pragma: no cover - dependency may not be present in local validation
    DefaultAzureCredential = None  # type: ignore[assignment]


def build_credential(settings: Settings) -> Any | None:
    if DefaultAzureCredential is None:
        return None
    if not settings.azure_use_managed_identity and settings.cosmos_key:
        return settings.cosmos_key
    return DefaultAzureCredential(exclude_interactive_browser_credential=True)
