from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from app.api.dependencies import ServiceContainer  # noqa: E402
from app.application.repositories import InMemoryMonitoringRepository  # noqa: E402
from app.application.services.context_service import ContextService  # noqa: E402
from app.application.services.dashboard_service import DashboardService  # noqa: E402
from app.application.services.finding_service import FindingService  # noqa: E402
from app.application.services.run_service import RunService  # noqa: E402
from app.config.settings import Settings  # noqa: E402
from app.infrastructure.azure.monitor_client import NullMonitorQueryClient  # noqa: E402
from app.infrastructure.azure.resource_graph_client import NullResourceGraphQueryClient  # noqa: E402
from app.infrastructure.azure.resource_manager_client import NullResourceManagerClient  # noqa: E402
from app.main import create_app  # noqa: E402
from app.monitoring.orchestrator import DefaultMonitoringOrchestrator  # noqa: E402


def build_test_container() -> ServiceContainer:
    settings = Settings(auth_enabled=False, use_in_memory_repository=True, static_assets_dir=None)
    repository = InMemoryMonitoringRepository(settings.default_tenant_id)
    resource_manager_client = NullResourceManagerClient()
    orchestrator = DefaultMonitoringOrchestrator(
        repository=repository,
        resource_graph_client=NullResourceGraphQueryClient(),
        resource_manager_client=resource_manager_client,
        monitor_client=NullMonitorQueryClient(),
        settings=settings,
    )
    return ServiceContainer(
        settings=settings,
        repository=repository,
        orchestrator=orchestrator,
        resource_graph_client=NullResourceGraphQueryClient(),
        resource_manager_client=resource_manager_client,
        context_service=ContextService(repository, settings, resource_manager_client),
        dashboard_service=DashboardService(repository, settings, NullResourceGraphQueryClient()),
        finding_service=FindingService(repository, settings),
        run_service=RunService(repository, orchestrator, settings),
    )


def create_test_client() -> TestClient:
    app = create_app(settings=Settings(auth_enabled=False, use_in_memory_repository=True), container=build_test_container())
    return TestClient(app)
