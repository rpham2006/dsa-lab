"""FastAPI app factory."""

from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import models  # noqa: F401  (registers the tables on Base.metadata)
from .algorithms_api import router as algorithms_router
from .config import Settings, load_settings
from .db import make_engine, make_sessionmaker

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def origin_allowed(request: Request, settings: Settings) -> bool:
    """Block cross-site form posts. Browsers always send Origin on those."""
    origin = request.headers.get("origin")
    if origin is None:  # not a browser (curl, tests); cookies are not at risk
        return True
    return origin in settings.allowed_origins or urlsplit(origin).netloc == request.headers.get("host")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    app = FastAPI(title="DSA Lab", docs_url=None, redoc_url=None)
    app.state.settings = settings
    app.state.engine = make_engine(settings.database_url)
    app.state.sessionmaker = make_sessionmaker(app.state.engine)

    @app.middleware("http")
    async def security(request: Request, call_next):
        if request.method not in SAFE_METHODS and not origin_allowed(request, settings):
            return JSONResponse({"detail": "Cross-site request blocked"}, status_code=403)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(algorithms_router)
    return app


app = create_app()
