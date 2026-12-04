import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from bracc.config import settings
from bracc.dependencies import close_driver, init_driver
from bracc.middleware.cpf_masking import CPFMaskingMiddleware
from bracc.middleware.rate_limit import limiter
from bracc.middleware.security_headers import SecurityHeadersMiddleware
from bracc.routers import (
    auth,
    baseline,
    datasets,
    emendas,
    entity,
    graph,
    investigation,
    meta,
    patterns,
    public,
    search,
    snapshots,
    tcc_anomalias,
)
from bracc.services.auth_service import ensure_admin_user
from bracc.services.neo4j_service import ensure_schema

_logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    weak_or_default_jwt = (
        settings.jwt_secret_key == "change-me-in-production"
        or len(settings.jwt_secret_key) < 32
    )
    if weak_or_default_jwt:
        msg = "JWT secret is weak or default — set JWT_SECRET_KEY env var (>= 32 chars)"
        app_env = settings.app_env.strip().lower()
        if app_env in {"dev", "test"}:
            _logger.warning("%s [allowed in %s]", msg, app_env)
        else:
            _logger.critical(msg)
            raise RuntimeError(msg)
    app_env = settings.app_env.strip().lower()
    if app_env not in {"dev", "test"} and settings.neo4j_password == "changeme":
        msg = "Neo4j default password not allowed in production — set NEO4J_PASSWORD"
        _logger.critical(msg)
        raise RuntimeError(msg)
    driver = await init_driver()
    app.state.neo4j_driver = driver
    await ensure_schema(driver)
    if settings.admin_email and settings.admin_password:
        try:
            async with driver.session(database=settings.neo4j_database) as session:
                if await ensure_admin_user(
                    session, settings.admin_email, settings.admin_password
                ):
                    _logger.info("Admin user created: %s", settings.admin_email)
        except Exception:
            _logger.exception("Admin bootstrap failed (API continues without it)")
    yield
    await close_driver()


app = FastAPI(
    title="BR-ACC Audit API",
    description=(
        "BR-ACC Audit — Plataforma de auditoria pública contínua baseada em "
        "grafos de conhecimento, ML explicável e GraphRAG"
    ),
    version="0.1.0",
    lifespan=lifespan,
    redirect_slashes=False,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware, app_env=settings.app_env)
app.add_middleware(CPFMaskingMiddleware)

app.include_router(meta.router)
app.include_router(public.router)
app.include_router(auth.router)
app.include_router(entity.router)
app.include_router(search.router)
app.include_router(graph.router)
app.include_router(patterns.router)
app.include_router(baseline.router)
app.include_router(investigation.router)
app.include_router(investigation.shared_router)
app.include_router(emendas.router)
app.include_router(tcc_anomalias.router)
app.include_router(snapshots.router)
app.include_router(datasets.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
