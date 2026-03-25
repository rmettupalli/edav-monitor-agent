from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import json
from base64 import urlsafe_b64decode
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status

try:
    from jose import JWTError, jwt
except ImportError:  # pragma: no cover - local validation fallback
    JWTError = ValueError  # type: ignore[assignment]
    jwt = None  # type: ignore[assignment]

from app.application.contracts import MonitoringOrchestrator, MonitoringRepository
from app.application.repositories import InMemoryMonitoringRepository, NoopMonitoringOrchestrator
from app.application.services.context_service import ContextService
from app.application.services.dashboard_service import DashboardService
from app.application.services.finding_service import FindingService
from app.application.services.run_service import RunService
from app.config.settings import Settings, get_settings
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser
from app.infrastructure.cosmos.repository import CosmosMonitoringRepository
from app.infrastructure.azure.credentials import build_credential
from app.infrastructure.azure.monitor_client import AzureMonitorQueryClient, NullMonitorQueryClient
from app.infrastructure.azure.resource_graph_client import AzureResourceGraphQueryClient, NullResourceGraphQueryClient
from app.infrastructure.azure.resource_manager_client import (
    AzureResourceManagerClient,
    NullResourceManagerClient,
)
from app.monitoring.orchestrator import DefaultMonitoringOrchestrator


@dataclass(slots=True)
class ServiceContainer:
    settings: Settings
    repository: MonitoringRepository
    orchestrator: MonitoringOrchestrator
    resource_graph_client: AzureResourceGraphQueryClient | NullResourceGraphQueryClient
    resource_manager_client: AzureResourceManagerClient | NullResourceManagerClient
    context_service: ContextService
    dashboard_service: DashboardService
    finding_service: FindingService
    run_service: RunService


@lru_cache(maxsize=1)
def build_default_container() -> ServiceContainer:
    settings = get_settings()
    repository: MonitoringRepository
    orchestrator: MonitoringOrchestrator

    if settings.repository_mode == "cosmos":
        repository = CosmosMonitoringRepository(settings=settings)
        credential = build_credential(settings)
        resource_graph = AzureResourceGraphQueryClient(credential=credential)
        resource_manager = AzureResourceManagerClient(credential=credential)
        monitor = AzureMonitorQueryClient(credential=credential, lookback_hours=settings.job_lookback_hours)
        orchestrator = DefaultMonitoringOrchestrator(
            repository=repository,
            resource_graph_client=resource_graph,
            resource_manager_client=resource_manager,
            monitor_client=monitor,
            settings=settings,
        )
    else:
        repository = InMemoryMonitoringRepository(settings.default_tenant_id)
        resource_graph = NullResourceGraphQueryClient()
        resource_manager = NullResourceManagerClient()
        orchestrator = DefaultMonitoringOrchestrator(
            repository=repository,
            resource_graph_client=resource_graph,
            resource_manager_client=resource_manager,
            monitor_client=NullMonitorQueryClient(),
            settings=settings,
        )
    return ServiceContainer(
        settings=settings,
        repository=repository,
        orchestrator=orchestrator,
        resource_graph_client=resource_graph,
        resource_manager_client=resource_manager,
        context_service=ContextService(repository, settings),
        dashboard_service=DashboardService(repository, settings, resource_graph),
        finding_service=FindingService(repository, settings),
        run_service=RunService(repository, orchestrator, settings),
    )


def get_container(request: Request) -> ServiceContainer:
    container = getattr(request.app.state, "container", None)
    if container is None:
        container = build_default_container()
        request.app.state.container = container
    return container


def get_settings_dependency(container: Annotated[ServiceContainer, Depends(get_container)]) -> Settings:
    return container.settings


def get_context_service(container: Annotated[ServiceContainer, Depends(get_container)]) -> ContextService:
    return ContextService(container.repository, container.settings, container.resource_manager_client)


def get_dashboard_service(container: Annotated[ServiceContainer, Depends(get_container)]) -> DashboardService:
    return container.dashboard_service


def get_finding_service(container: Annotated[ServiceContainer, Depends(get_container)]) -> FindingService:
    return container.finding_service


def get_run_service(container: Annotated[ServiceContainer, Depends(get_container)]) -> RunService:
    return container.run_service


def _parse_roles(raw_roles: object) -> list[str]:
    if raw_roles is None:
        return []
    if isinstance(raw_roles, list):
        return [str(item) for item in raw_roles]
    if isinstance(raw_roles, str):
        return [item for item in raw_roles.split() if item]
    return [str(raw_roles)]


def _decode_bearer_token(token: str) -> dict[str, object]:
    if jwt is None:
        try:
            payload = token.split(".")[1]
            padded = payload + "=" * (-len(payload) % 4)
            return json.loads(urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8"))
        except Exception as exc:  # pragma: no cover - defensive
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token") from exc
    try:
        return jwt.get_unverified_claims(token)
    except JWTError as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token") from exc


def get_current_user(
    request: Request,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
) -> AuthenticatedUser:
    settings = get_container(request).settings
    if not settings.auth_enabled:
        return AuthenticatedUser(
            subject=settings.dev_user_subject,
            tenant_id=settings.default_tenant_id,
            display_name=settings.dev_user_display_name,
            email=settings.dev_user_email,
            roles=settings.dev_roles,
            is_authenticated=False,
        )

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")

    claims = _decode_bearer_token(authorization.removeprefix("Bearer ").strip())
    roles = _parse_roles(claims.get("roles") or claims.get("app_roles") or claims.get("role"))
    return AuthenticatedUser(
        subject=str(claims.get("oid") or claims.get("sub") or settings.dev_user_subject),
        tenant_id=str(claims.get("tid") or settings.default_tenant_id),
        display_name=str(claims.get("name") or claims.get("preferred_username") or settings.dev_user_display_name),
        email=claims.get("preferred_username") if isinstance(claims.get("preferred_username"), str) else None,
        roles=roles,
        is_authenticated=True,
    )


def require_roles(*required_roles: AppRole):
    def dependency(user: Annotated[AuthenticatedUser, Depends(get_current_user)]) -> AuthenticatedUser:
        if not required_roles:
            return user
        if any(role.value in user.roles for role in required_roles):
            return user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Missing required role")

    return dependency
