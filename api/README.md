# EDAV Monitor API

FastAPI backend for the EDAV Monitor Agent.

This package provides:
- `/api/v1` endpoints for dashboard, findings, runs, scope, checks, and suppressions
- monitoring orchestration and Azure query adapters
- in-memory and Cosmos-backed repository implementations
- a scheduled job entrypoint for daily monitoring runs
