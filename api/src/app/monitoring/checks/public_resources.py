from __future__ import annotations

from urllib.parse import quote

from app.domain.enums import CheckSourceType, Severity
from app.domain.models import Finding, FindingEvidence, FindingSuppressionState, utc_now
from app.infrastructure.azure.resource_graph_client import ResourceGraphQuery
from app.monitoring.checks.base import CheckContext, MonitoringCheck, make_finding_key


class PublicNetworkEnabledResourcesCheck(MonitoringCheck):
    code = "public_network_enabled_resources"
    description = "Flags resources that still expose public network access within the monitored scope."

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
| where subscriptionId in~ ({", ".join("'" + sub_id + "'" for sub_id in subscription_ids)})
{resource_group_filter}
| where type !in~ ('microsoft.web/sites', 'microsoft.web/sites/slots', 'microsoft.datafactory/factories')
| extend publicNetworkAccess = tostring(properties.publicNetworkAccess)
| extend defaultAction = tostring(properties.networkAcls.defaultAction)
| extend exposureReason = case(
    type =~ 'microsoft.network/publicipaddresses', 'Public IP address resource',
    publicNetworkAccess =~ 'Enabled', 'Public network access enabled',
    type =~ 'microsoft.storage/storageaccounts' and (isempty(publicNetworkAccess) or publicNetworkAccess !~ 'Disabled') and defaultAction =~ 'Allow', 'Storage account allows public network traffic',
    type =~ 'microsoft.keyvault/vaults' and (isempty(publicNetworkAccess) or publicNetworkAccess !~ 'Disabled'), 'Key Vault public network access enabled or not disabled',
    type =~ 'microsoft.sql/servers' and (isempty(publicNetworkAccess) or publicNetworkAccess !~ 'Disabled'), 'SQL server public network access enabled or not disabled',
    type =~ 'microsoft.containerregistry/registries' and (isempty(publicNetworkAccess) or publicNetworkAccess !~ 'Disabled'), 'Container registry public network access enabled or not disabled',
    type =~ 'microsoft.documentdb/databaseaccounts' and (isempty(publicNetworkAccess) or publicNetworkAccess !~ 'Disabled'), 'Cosmos DB public network access enabled or not disabled',
    ''
)
| where exposureReason != ''
| project id, name, subscriptionId, resourceGroup, resourceType=type, exposureReason, publicNetworkAccess, defaultAction
""",
            )
        )
        findings: list[Finding] = []
        for row in rows:
            resource_id = str(row["id"])
            exposure_reason = str(row.get("exposureReason") or "public_network_enabled")
            findings.append(
                Finding(
                    tenant_id=context.tenant_id,
                    finding_key=make_finding_key(context.tenant_id, self.code, resource_id, exposure_reason),
                    severity=Severity.HIGH,
                    check_code=self.code,
                    category="network",
                    subscription_id=str(row["subscriptionId"]),
                    resource_group_name=str(row.get("resourceGroup") or ""),
                    resource_id=resource_id,
                    resource_type=str(row.get("resourceType") or ""),
                    resource_name=str(row.get("name") or resource_id.rsplit("/", 1)[-1]),
                    problem_discriminator=exposure_reason,
                    title="Resource exposes public network access",
                    summary=exposure_reason,
                    last_run_id=context.run_id,
                    evidence=FindingEvidence(
                        query_source=CheckSourceType.RESOURCE_GRAPH,
                        fields={
                            "exposureReason": exposure_reason,
                            "publicNetworkAccess": row.get("publicNetworkAccess"),
                            "defaultAction": row.get("defaultAction"),
                        },
                    ),
                    suppression=FindingSuppressionState(),
                    portal_url=f"https://portal.azure.com/#resource{quote(resource_id, safe='/#:?=&')}",
                    updated_at=utc_now(),
                )
            )
        return findings
