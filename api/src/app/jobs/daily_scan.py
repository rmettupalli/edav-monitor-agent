from __future__ import annotations

import asyncio

from app.api.dependencies import build_default_container
from app.domain.enums import RunTriggerType


async def main() -> None:
    container = build_default_container()
    await container.run_service.trigger_run(
        container.settings.default_tenant_id,
        triggered_by="container-app-job",
        trigger_type=RunTriggerType.SCHEDULE,
    )


if __name__ == "__main__":
    asyncio.run(main())
