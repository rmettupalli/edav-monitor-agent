from __future__ import annotations

from datetime import UTC, datetime

from app.application.contracts import MonitoringOrchestrator, MonitoringRepository
from app.config.settings import Settings
from app.domain.enums import RunStatus, RunTriggerType
from app.domain.models import MonitorRun
from app.shared.exceptions import ConflictError, NotFoundError


class RunService:
    def __init__(self, repository: MonitoringRepository, orchestrator: MonitoringOrchestrator, settings: Settings) -> None:
        self._repository = repository
        self._orchestrator = orchestrator
        self._settings = settings

    async def list_runs(self, tenant_id: str) -> list[MonitorRun]:
        return await self._repository.list_runs(tenant_id)

    async def get_run(self, tenant_id: str, run_id: str) -> MonitorRun:
        run = await self._repository.get_run(tenant_id, run_id)
        if run is None:
            raise NotFoundError(f"Run '{run_id}' was not found")
        return run

    async def trigger_run(
        self,
        tenant_id: str,
        *,
        triggered_by: str | None,
        trigger_type: RunTriggerType = RunTriggerType.MANUAL,
    ) -> MonitorRun:
        run_id = f"{datetime.now(UTC).date().isoformat()}:{trigger_type.value}"
        if not await self._repository.acquire_run_lock(tenant_id, run_id):
            raise ConflictError("A monitoring run is already active")

        try:
            result = await self._orchestrator.execute(
                tenant_id=tenant_id,
                triggered_by=triggered_by,
                trigger_type=trigger_type.value,
            )
            run = self._normalize_run(result.run, tenant_id, trigger_type, triggered_by)
            for finding in result.findings:
                await self._repository.upsert_finding(finding)
            for event in result.events:
                await self._repository.append_event(event)
            await self._repository.upsert_run(run)
            return run
        except Exception as exc:
            failed_run = MonitorRun(
                tenant_id=tenant_id,
                run_id=run_id,
                trigger_type=trigger_type,
                status=RunStatus.FAILED,
                started_at=datetime.now(UTC),
                completed_at=datetime.now(UTC),
                created_by=triggered_by,
                notes=str(exc),
                errors=[str(exc)],
            )
            await self._repository.upsert_run(failed_run)
            raise
        finally:
            await self._repository.release_run_lock(tenant_id, run_id)

    def _normalize_run(
        self,
        run: MonitorRun,
        tenant_id: str,
        trigger_type: RunTriggerType,
        triggered_by: str | None,
    ) -> MonitorRun:
        run.tenant_id = tenant_id
        run.trigger_type = trigger_type
        run.created_by = triggered_by
        run.status = run.status or RunStatus.COMPLETED
        run.started_at = run.started_at or datetime.now(UTC)
        run.completed_at = run.completed_at or datetime.now(UTC)
        return run

