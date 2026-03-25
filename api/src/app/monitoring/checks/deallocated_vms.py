from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.infrastructure.azure.resource_graph_client import ResourceGraphQuery
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class DeallocatedVirtualMachinesCheck(MonitoringCheck):
    code = "deallocated_virtual_machines"
    description = "Flags virtual machines that are currently deallocated."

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
| where type =~ 'microsoft.compute/virtualmachines'
{resource_group_filter}
| extend powerState = tostring(properties.extended.instanceView.powerState.code)
| where powerState has_cs 'deallocated'
| project id, name, subscriptionId, resourceGroup, resourceType=type, powerState
""",
            )
        )

        findings: list[Finding] = []
        for row in rows:
            resource_id = str(row["id"])
            power_state = str(row.get("powerState") or "PowerState/deallocated")
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, power_state),
                    severity=Severity.MEDIUM,
                    check_code=self.code,
                    category="compute",
                    subscription_id=str(row["subscriptionId"]),
                    resource_group_name=str(row.get("resourceGroup") or ""),
                    resource_id=resource_id,
                    resource_type=str(row.get("resourceType") or "microsoft.compute/virtualmachines"),
                    resource_name=str(row.get("name") or resource_id.rsplit("/", 1)[-1]),
                    problem_discriminator=power_state,
                    title="Virtual machine is deallocated",
                    summary=f"VM power state is {power_state}.",
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(
                        query_source=CheckSourceType.RESOURCE_GRAPH,
                        fields={"powerState": power_state},
                    ),
                    suppression=FindingSuppressionState(),
                    portal_url=f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
