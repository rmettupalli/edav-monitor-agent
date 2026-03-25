from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

import requests

try:  # pragma: no cover - optional dependency
    from azure.mgmt.alertsmanagement import AlertsManagementClient
except ImportError:  # pragma: no cover
    AlertsManagementClient = None  # type: ignore[assignment]


@dataclass(slots=True)
class MonitorAlertRecord:
    source: str
    subscription_id: str
    resource_id: str
    resource_group_name: str | None
    title: str
    summary: str
    severity: str
    portal_url: str | None = None
    evidence: dict[str, Any] | None = None


class NullMonitorQueryClient:
    async def list_active_alerts(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        return []

    async def list_service_health(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        return []

    async def list_resource_health(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        return []


class AzureMonitorQueryClient:
    def __init__(self, credential: Any | None, lookback_hours: int = 24) -> None:
        self._credential = credential
        self._lookback_hours = lookback_hours

    async def list_active_alerts(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        if self._credential is None:
            return []

        alerts: list[MonitorAlertRecord] = []
        access_token = self._credential.get_token("https://management.azure.com/.default").token
        for subscription_id in subscription_ids:
            params = {
                "api-version": "2019-03-01",
                "monitorCondition": "Fired",
                "severity": "Sev0,Sev1",
                "alertState": "New,Acknowledged",
                "timeRange": "1d",
            }
            url = (
                f"https://management.azure.com/subscriptions/{subscription_id}/providers/Microsoft.AlertsManagement/alerts?"
                f"{urlencode(params)}"
            )
            response = requests.get(
                url,
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=60,
            )
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("value", []):
                essentials = (item.get("properties") or {}).get("essentials") or {}
                if not essentials:
                    continue
                target_resource = essentials.get("targetResource") or f"/subscriptions/{subscription_id}"
                alerts.append(
                    MonitorAlertRecord(
                        source="alerts_management",
                        subscription_id=subscription_id,
                        resource_id=target_resource,
                        resource_group_name=essentials.get("targetResourceGroup"),
                        title=str(essentials.get("alertRule") or item.get("name") or "Critical alert"),
                        summary=str(essentials.get("description") or "Active critical Azure Monitor alert"),
                        severity=str(essentials.get("severity") or "Sev1").lower(),
                        portal_url=f"https://portal.azure.com/#view/Microsoft_Azure_Monitoring/AlertDetailsV2.ReactView/alertId/{item.get('id', '')}",
                        evidence={
                            "alertState": essentials.get("alertState"),
                            "monitorCondition": essentials.get("monitorCondition"),
                            "monitorService": essentials.get("monitorService"),
                            "signalType": essentials.get("signalType"),
                            "startDateTime": essentials.get("startDateTime"),
                            "targetResourceName": essentials.get("targetResourceName"),
                            "targetResourceType": essentials.get("targetResourceType"),
                        },
                    )
                )
        return alerts

    async def list_service_health(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        _ = datetime.now(UTC) - timedelta(hours=self._lookback_hours)
        return []

    async def list_resource_health(self, subscription_ids: list[str]) -> list[MonitorAlertRecord]:
        _ = datetime.now(UTC) - timedelta(hours=self._lookback_hours)
        return []
