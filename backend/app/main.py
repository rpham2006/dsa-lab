"""FastAPI app factory."""

from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from . import models  # noqa: F401  (registers the tables on Base.metadata)
from .algorithms_api import router as algorithms_router
from .auth_api import router as auth_router
from .config import Settings, load_settings
from .db import make_engine, make_sessionmaker
from .static import mount_frontend
from .progress_api import router as progress_router
from .quiz_api import router as quiz_router
from .security import RateLimiter

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
MAX_BODY_BYTES = 64 * 1024
# React sets a few inline style attributes (bar heights), so styles allow 'unsafe-inline'. Scripts do not.
CSP = ("default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
HSTS = "max-age=31536000; includeSubDomains"


def is_expensive(request: Request) -> bool:
    """Routes that run algorithms or build quizzes cost real CPU, so they get their own limit."""
    path = request.url.path
    return request.method == "POST" and (path.startswith("/api/quiz/") or (path.startswith("/api/algorithms/") and path.endswith("/run")))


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
    # Failed log-ins: 5 per account and 20 per address in 10 minutes. Sign-ups: 10 per address per hour.
    app.state.login_limiter = RateLimiter(5, 600)
    app.state.login_ip_limiter = RateLimiter(20, 600)
    app.state.register_limiter = RateLimiter(10, 3600)
    app.state.compute_limiter = RateLimiter(120, 60)  # algorithm runs and quizzes: 120 per minute per address

    @app.middleware("http")
    async def security(request: Request, call_next):
        if request.method not in SAFE_METHODS and not origin_allowed(request, settings):
            return JSONResponse({"detail": "Cross-site request blocked"}, status_code=403)
        if int(request.headers.get("content-length") or 0) > MAX_BODY_BYTES:
            return JSONResponse({"detail": "That request is too large."}, status_code=413)
        if is_expensive(request):
            who = request.client.host if request.client else "unknown"
            if app.state.compute_limiter.blocked(who):
                return JSONResponse({"detail": "Slow down a little and try again in a minute."}, status_code=429)
            app.state.compute_limiter.record(who)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        if settings.cookie_secure:  # only when the site is served over HTTPS
            response.headers["Strict-Transport-Security"] = HSTS
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    @app.exception_handler(RequestValidationError)
    async def bad_request(_request: Request, _error: RequestValidationError):
        # One plain sentence, so the page can always show it as text.
        return JSONResponse({"detail": "That request was not understood. Check what you typed."}, status_code=422)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(algorithms_router)
    app.include_router(auth_router)
    app.include_router(quiz_router)
    app.include_router(progress_router)
    if settings.frontend_dir is not None:
        mount_frontend(app, settings.frontend_dir)  # last, so it never hides an API route
    return app


app = create_app()
