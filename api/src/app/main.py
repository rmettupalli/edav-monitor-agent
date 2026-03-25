from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import dependencies
from app.api.routes import auth, checks, dashboard, findings, health, resource_groups, runs, subscriptions, suppressions
from app.config.settings import Settings, get_settings
from app.shared.exceptions import ConflictError, InvalidRequestError, NotFoundError, PermissionDeniedError
from app.shared.logging import configure_logging, get_logger

logger = get_logger(__name__)


def create_app(settings: Settings | None = None, container: dependencies.ServiceContainer | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.state.settings = settings
    app.state.container = container or dependencies.build_default_container()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(dashboard.router, prefix=settings.api_prefix)
    app.include_router(subscriptions.router, prefix=settings.api_prefix)
    app.include_router(resource_groups.router, prefix=settings.api_prefix)
    app.include_router(checks.router, prefix=settings.api_prefix)
    app.include_router(runs.router, prefix=settings.api_prefix)
    app.include_router(findings.router, prefix=settings.api_prefix)
    app.include_router(suppressions.router, prefix=settings.api_prefix)

    static_dir = Path(settings.static_assets_dir).resolve() if settings.static_assets_dir else None
    if static_dir and static_dir.exists():
        app.mount("/assets", StaticFiles(directory=static_dir, html=False), name="assets")

    @app.get("/", response_model=None)
    async def root():
        if static_dir and (static_dir / "index.html").exists():
            return FileResponse(static_dir / "index.html")
        return {"service": settings.app_name, "status": "ok", "docs": "/docs"}

    if static_dir and (static_dir / "index.html").exists():
        @app.get("/{full_path:path}", include_in_schema=False, response_model=None)
        async def spa_fallback(full_path: str):
            if full_path.startswith("api/") or full_path in {"docs", "openapi.json", "redoc"}:
                return {"detail": "Not found"}
            requested = static_dir / full_path
            if requested.exists() and requested.is_file():
                return FileResponse(requested)
            return FileResponse(static_dir / "index.html")


    @app.exception_handler(NotFoundError)
    async def not_found_handler(_: Request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(ConflictError)
    async def conflict_handler(_: Request, exc: ConflictError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(PermissionDeniedError)
    async def forbidden_handler(_: Request, exc: PermissionDeniedError):
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(InvalidRequestError)
    async def invalid_request_handler(_: Request, exc: InvalidRequestError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    return app


app = create_app()
