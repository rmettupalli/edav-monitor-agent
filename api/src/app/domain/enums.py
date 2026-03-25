from __future__ import annotations

from enum import StrEnum


class AppRole(StrEnum):
    READER = "Monitor.Reader"
    OPERATOR = "Monitor.Operator"
    ADMIN = "Monitor.Admin"


class Severity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingStatus(StrEnum):
    OPEN = "open"
    EXEMPTED = "exempted"
    OUT_OF_SCOPE = "out_of_scope"
    CLOSED = "closed"


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class RunTriggerType(StrEnum):
    SCHEDULE = "schedule"
    MANUAL = "manual"


class CheckSourceType(StrEnum):
    RESOURCE_GRAPH = "resource_graph"
    ARM = "arm"
    ALERTS = "alerts"
