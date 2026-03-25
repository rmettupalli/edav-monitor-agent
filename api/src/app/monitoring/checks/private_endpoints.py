from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.infrastructure.azure.resource_graph_client import ResourceGraphQuery
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class DisconnectedPrivateEndpointsCheck(MonitoringCheck):
    code = "disconnected_private_endpoints"
    description = "Flags private endpoints with disconnected, pending, rejected, or failed connection state."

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
| where type =~ 'microsoft.network/privateendpoints'
{resource_group_filter}
| mv-expand connections = properties.privateLinkServiceConnections
| extend connectionState = tostring(connections.properties.privateLinkServiceConnectionState.status)
| extend privateLinkServiceId = tostring(connections.properties.privateLinkServiceId)
| extend rg = resourceGroup
| where isnull(connectionState) or connectionState !in~ ('Approved', 'Connected')
| project id, name, subscriptionId, resourceGroup=rg, resourceType=type, connectionState, privateLinkServiceId
""",
            )
        )
        findings: list[Finding] = []
        for row in rows:
            resource_id = str(row["id"])
            connection_state = str(row.get("connectionState") or "Unknown")
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, connection_state),
                    severity=Severity.CRITICAL,
                    check_code=self.code,
                    category="network",
                    subscription_id=str(row["subscriptionId"]),
                    resource_group_name=str(row.get("resourceGroup") or ""),
                    resource_id=resource_id,
                    resource_type=str(row.get("resourceType") or "Microsoft.Network/privateEndpoints"),
                    resource_name=str(row.get("name") or resource_id.rsplit("/", 1)[-1]),
                    problem_discriminator=connection_state,
                    title="Private endpoint connection requires attention",
                    summary=f"Connection state is {connection_state}.",
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(
                        query_source=CheckSourceType.RESOURCE_GRAPH,
                        fields={"connectionState": connection_state, "privateLinkServiceId": row.get("privateLinkServiceId")},
                    ),
                    suppression=FindingSuppressionState(),
                    portal_url=f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
