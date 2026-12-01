import os
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from . import models
from .routers import auth, tnp_admin, student, jobs, tests, historical

DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

_UNSET = object()


def get_allowed_origins(
    raw_origins: object = _UNSET,
    app_env: str | None = None,
) -> list[str]:
    """
    Parse and validate origins into a cleaned list.
    Accepts a comma-separated string, a sequence of origins, or defaults to environment.
    Trims whitespace, ignores empty entries, and disallows wildcards ('*')
    when credentials are enabled.

    In development mode (default):
    Falls back to local development origins if raw_origins is None or unset.

    In production mode (e.g. APP_ENV=production):
    Requires a valid, non-empty ALLOWED_ORIGINS configuration. Fails fast with
    a clear configuration error if it is missing, empty, or contains no usable origins.
    """
    if app_env is None:
        app_env = os.getenv("APP_ENV", "development")
    is_production = app_env.strip().lower() in ("production", "prod")

    if raw_origins is _UNSET:
        raw_origins = os.getenv("ALLOWED_ORIGINS")

    if raw_origins is None:
        if is_production:
            raise RuntimeError(
                "ALLOWED_ORIGINS must be set in production mode."
            )
        return list(DEFAULT_ORIGINS)

    if isinstance(raw_origins, (list, tuple, set)):
        items = [str(item) for item in raw_origins]
    else:
        items = str(raw_origins).split(",")

    parsed = [
        origin.strip()
        for origin in items
        if origin.strip() and origin.strip() != "*"
    ]

    if is_production and not parsed:
        raise RuntimeError(
            "ALLOWED_ORIGINS must contain at least one valid, non-wildcard origin in production mode."
        )

    return parsed


def create_app(
    allowed_origins: list[str] | None = None,
    app_env: str | None = None,
) -> FastAPI:
    application = FastAPI(title="AI Placement Platform API", version="1.0")

    if allowed_origins is None:
        origins = get_allowed_origins(app_env=app_env)
    else:
        origins = get_allowed_origins(raw_origins=allowed_origins, app_env=app_env)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(auth.router)
    application.include_router(tnp_admin.router)
    application.include_router(student.router)
    application.include_router(jobs.router)
    application.include_router(tests.router)
    application.include_router(historical.router, prefix="/historical", tags=["Historical Intelligence"])

    @application.get("/")
    def health_check():
        return {"status": "success", "message": "API is online"}

    @application.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        if isinstance(exc, (HTTPException, StarletteHTTPException)):
            return await http_exception_handler(request, exc)
        logging.getLogger("app.main").error(f"Unhandled error on {request.method} {request.url.path}: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred. Please try again."},
        )

    return application


app = create_app()