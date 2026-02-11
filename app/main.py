import time
from datetime import datetime, timezone

from fastapi import FastAPI, Request, Response
from fastapi.responses import PlainTextResponse, JSONResponse
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

from .config import settings
from .checks import http_dependency_check

app = FastAPI(title=settings.service_name, version=settings.version)

START_TIME = time.time()
STARTED_AT = datetime.now(timezone.utc).isoformat()

# ---- Prometheus metrics ----
REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status_code"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)
READINESS_GAUGE = Gauge(
    "service_readiness",
    "1 if ready, 0 otherwise",
)

# ---- Middleware: basic structured request logging + metrics ----
@app.middleware("http")
async def metrics_and_logging(request: Request, call_next):
    path = request.url.path
    method = request.method
    start = time.time()

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        elapsed = time.time() - start
        REQUEST_LATENCY.labels(method=method, path=path).observe(elapsed)
        sc = locals().get("status_code", 500)
        REQUESTS_TOTAL.labels(method=method, path=path, status_code=str(sc)).inc()

        client = request.client.host if request.client else "unknown"
        print(
            f'{datetime.now(timezone.utc).isoformat()} method={method} path="{path}" '
            f"status={sc} duration_ms={int(elapsed*1000)} client={client}"
        )

@app.get("/", response_class=JSONResponse)
async def root():
    return {
        "service": settings.service_name,
        "version": settings.version,
        "started_at": STARTED_AT,
        "message": "ok",
    }

@app.get("/healthz", response_class=JSONResponse)
async def healthz():
    # Liveness: if the process can answer, it's alive.
    return {"status": "ok"}

@app.get("/readyz", response_class=JSONResponse)
async def readyz():
    # Readiness: check dependencies (optional)
    ok, dep = await http_dependency_check(settings.dependency_url, settings.readiness_timeout_seconds)
    READINESS_GAUGE.set(1 if ok else 0)

    if ok:
        return {"ready": True, "dependency": dep}

    return JSONResponse(
        status_code=503,
        content={"ready": False, "dependency": dep},
    )

@app.get("/status", response_class=JSONResponse)
async def status():
    uptime_seconds = int(time.time() - START_TIME)
    ok, dep = await http_dependency_check(settings.dependency_url, settings.readiness_timeout_seconds)
    READINESS_GAUGE.set(1 if ok else 0)

    return {
        "service": settings.service_name,
        "version": settings.version,
        "started_at": STARTED_AT,
        "uptime_seconds": uptime_seconds,
        "ready": ok,
        "dependency": dep,
    }

@app.get("/metrics")
async def metrics():
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)

# Nice-to-have: force a 500 to test monitoring/alerts
@app.get("/debug/fail", response_class=PlainTextResponse)
async def debug_fail():
    return PlainTextResponse("intentional failure", status_code=500)
