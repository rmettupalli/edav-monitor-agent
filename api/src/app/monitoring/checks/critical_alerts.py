from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class CriticalAlertsCheck(MonitoringCheck):
    code = "critical_alerts_v1"
    description = "Flags active Sev0/Sev1 Azure alerts plus service and resource health events."

    async def execute(self, context: CheckContext) -> list[Finding]:
        subscription_ids = [item.subscription_id for item in context.subscriptions if item.enabled]
        findings: list[Finding] = []
        for record in [
            *(await context.monitor_client.list_active_alerts(subscription_ids)),
            *(await context.monitor_client.list_service_health(subscription_ids)),
            *(await context.monitor_client.list_resource_health(subscription_ids)),
        ]:
            resource_id = record.resource_id
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, record.title),
                    severity=Severity.CRITICAL if "sev0" in record.severity or "sev1" in record.severity else Severity.HIGH,
                    check_code=self.code,
                    category="monitoring",
                    subscription_id=record.subscription_id,
                    resource_group_name=record.resource_group_name,
                    resource_id=resource_id,
                    resource_type="microsoft.alertsmanagement/alerts",
                    resource_name=resource_id.rsplit("/", 1)[-1] if "/" in resource_id else record.title,
                    problem_discriminator=record.source,
                    title=record.title,
                    summary=record.summary,
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(query_source=CheckSourceType.ALERTS, fields=record.evidence or {"source": record.source}),
                    suppression=FindingSuppressionState(),
                    portal_url=record.portal_url or f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
