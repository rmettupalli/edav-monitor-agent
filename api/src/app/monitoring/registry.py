from __future__ import annotations

from app.monitoring.checks.critical_alerts import CriticalAlertsCheck
from app.monitoring.checks.deallocated_vms import DeallocatedVirtualMachinesCheck
from app.monitoring.checks.base import MonitoringCheck
from app.monitoring.checks.disks import UnattachedManagedDisksCheck
from app.monitoring.checks.orphaned_nsgs import OrphanedNetworkSecurityGroupsCheck
from app.monitoring.checks.private_endpoints import DisconnectedPrivateEndpointsCheck
from app.monitoring.checks.public_resources import PublicNetworkEnabledResourcesCheck


def build_default_checks() -> list[MonitoringCheck]:
    return [
        DisconnectedPrivateEndpointsCheck(),
        UnattachedManagedDisksCheck(),
        PublicNetworkEnabledResourcesCheck(),
        DeallocatedVirtualMachinesCheck(),
        OrphanedNetworkSecurityGroupsCheck(),
        CriticalAlertsCheck(),
    ]
