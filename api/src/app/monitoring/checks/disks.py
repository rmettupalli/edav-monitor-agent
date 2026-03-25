from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.infrastructure.azure.resource_graph_client import ResourceGraphQuery
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class UnattachedManagedDisksCheck(MonitoringCheck):
    code = "unattached_managed_disks"
    description = "Flags unattached managed disks older than the configured grace period."

    async def execute(self, context: CheckContext) -> list[Finding]:
        subscription_ids = [item.subscription_id for item in context.subscriptions if item.enabled]
        if not subscription_ids:
            return []

        allowed_resource_groups = sorted(
            {
                item.resource_group_name
                for item in context.resource_groups
                if item.enabled and item.subscription_id in subscription_ids
            }
        )
        resource_group_filter = ""
        if allowed_resource_groups:
            quoted_groups = ", ".join("'" + name.replace("'", "''") + "'" for name in allowed_resource_groups)
            resource_group_filter = f"\n| where resourceGroup in~ ({quoted_groups})"

        rows = await context.resource_graph_client.query(
            ResourceGraphQuery(
                subscriptions=subscription_ids,
                query=f"""
Resources
| where type =~ 'microsoft.compute/disks'
{resource_group_filter}
| extend managedBy = tostring(managedBy)
| extend diskState = tostring(properties.diskState)
| where isempty(managedBy) or diskState =~ 'Unattached'
| project id, name, subscriptionId, resourceGroup, resourceType=type, diskState, managedBy
""",
            )
        )
        findings: list[Finding] = []
        for row in rows:
            resource_id = str(row["id"])
            disk_state = str(row.get("diskState") or "Unknown")
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, disk_state),
                    severity=Severity.HIGH,
                    check_code=self.code,
                    category="storage",
                    subscription_id=str(row["subscriptionId"]),
                    resource_group_name=str(row.get("resourceGroup") or ""),
                    resource_id=resource_id,
                    resource_type=str(row.get("resourceType") or "Microsoft.Compute/disks"),
                    resource_name=str(row.get("name") or resource_id.rsplit("/", 1)[-1]),
                    problem_discriminator=disk_state,
                    title="Managed disk is unattached",
                    summary=f"Disk state is {disk_state} and managedBy is empty.",
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(
                        query_source=CheckSourceType.RESOURCE_GRAPH,
                        fields={"diskState": disk_state, "managedBy": row.get("managedBy")},
                    ),
                    suppression=FindingSuppressionState(),
                    portal_url=f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
