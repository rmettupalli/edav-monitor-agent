from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.infrastructure.azure.resource_graph_client import ResourceGraphQuery
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class OrphanedNetworkResourcesCheck(MonitoringCheck):
    code = "orphaned_network_resources"
    description = "Flags orphaned NICs, public IPs, NSGs, and route tables."

    async def execute(self, context: CheckContext) -> list[Finding]:
        subscription_ids = [item.subscription_id for item in context.subscriptions if item.enabled]
        if not subscription_ids:
            return []

        rows = await context.resource_graph_client.query(
            ResourceGraphQuery(
                subscriptions=subscription_ids,
                query="""
Resources
| where type in~ ('microsoft.network/networkinterfaces', 'microsoft.network/publicipaddresses', 'microsoft.network/networksecuritygroups', 'microsoft.network/routetables')
| extend nicVm = tostring(properties.virtualMachine.id)
| extend nicPe = tostring(properties.privateEndpoint.id)
| extend ipConfigCount = array_length(properties.ipConfigurations)
| extend subnetCount = array_length(properties.subnets)
| extend networkInterfaceCount = array_length(properties.networkInterfaces)
| extend issueType = case(
    type =~ 'microsoft.network/networkinterfaces' and isempty(nicVm) and isempty(nicPe), 'unattached_nic',
    type =~ 'microsoft.network/publicipaddresses' and (isnull(ipConfigCount) or ipConfigCount == 0), 'unattached_public_ip',
    type =~ 'microsoft.network/networksecuritygroups' and (isnull(subnetCount) or subnetCount == 0) and (isnull(networkInterfaceCount) or networkInterfaceCount == 0), 'unattached_nsg',
    type =~ 'microsoft.network/routetables' and (isnull(subnetCount) or subnetCount == 0), 'unattached_route_table',
    ''
)
| where issueType != ''
| project id, name, subscriptionId, resourceGroup, resourceType=type, issueType
""",
            )
        )
        findings: list[Finding] = []
        for row in rows:
            resource_id = str(row["id"])
            issue_type = str(row.get("issueType") or "orphaned_resource")
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, issue_type),
                    severity=Severity.MEDIUM,
                    check_code=self.code,
                    category="network",
                    subscription_id=str(row["subscriptionId"]),
                    resource_group_name=str(row.get("resourceGroup") or ""),
                    resource_id=resource_id,
                    resource_type=str(row.get("resourceType") or ""),
                    resource_name=str(row.get("name") or resource_id.rsplit("/", 1)[-1]),
                    problem_discriminator=issue_type,
                    title="Network resource appears orphaned",
                    summary=f"Detected orphaned network resource pattern: {issue_type}.",
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(query_source=CheckSourceType.RESOURCE_GRAPH, fields={"issueType": issue_type}),
                    suppression=FindingSuppressionState(),
                    portal_url=f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
