from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "api/.env"), extra="ignore")

    app_name: str = "EDAV Resource Monitor API"
    environment: str = "development"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    api_allowed_origins: str = "*"
    default_tenant_id: str = "cdc.onmicrosoft.com"
    auth_enabled: bool = False
    auth_issuer: str | None = None
    auth_audience: str | None = None
    default_scanner_timezone: str = "America/New_York"
    daily_scan_hour: int = 6
    daily_scan_minute: int = 0
    job_lookback_hours: int = 24
    private_endpoint_grace_hours: int = 1
    unattached_disk_grace_hours: int = 24
    dev_user_subject: str = "dev-user"
    dev_user_display_name: str = "EDAV Developer"
    dev_user_email: str = "dev-user@localhost"
    dev_user_roles: str = "Monitor.Reader,Monitor.Operator,Monitor.Admin"
    static_assets_dir: str | None = None
    cosmos_account_uri: str | None = None
    cosmos_database_name: str = "edav-monitor-db"
    cosmos_config_container: str = "config"
    cosmos_runs_container: str = "runs"
    cosmos_findings_container: str = "active_findings"
    cosmos_events_container: str = "finding_events"
    cosmos_key: str | None = None
    use_in_memory_repository: bool = False
    azure_use_managed_identity: bool = True

    @property
    def allowed_origin_list(self) -> list[str]:
        if self.api_allowed_origins.strip() == "*":
            return ["*"]
        return [item.strip() for item in self.api_allowed_origins.split(",") if item.strip()]

    @property
    def dev_roles(self) -> list[str]:
        return [item.strip() for item in self.dev_user_roles.split(",") if item.strip()]

    @property
    def repository_mode(self) -> str:
        if self.use_in_memory_repository or not self.cosmos_account_uri:
            return "memory"
        return "cosmos"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
