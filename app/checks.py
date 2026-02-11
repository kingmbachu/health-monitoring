import time
from typing import Dict, Any, Tuple

import httpx


async def http_dependency_check(url: str, timeout_seconds: float) -> Tuple[bool, Dict[str, Any]]:
    """
    Returns (ok, details). If url is empty, it's treated as OK (no dependency configured).
    """
    if not url.strip():
        return True, {"enabled": False, "reason": "DEPENDENCY_URL not set"}

    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            resp = await client.get(url)

        elapsed_ms = int((time.time() - start) * 1000)
        ok = 200 <= resp.status_code < 300

        return ok, {
            "enabled": True,
            "url": url,
            "status_code": resp.status_code,
            "latency_ms": elapsed_ms,
        }
    except Exception as e:
        elapsed_ms = int((time.time() - start) * 1000)
        return False, {
            "enabled": True,
            "url": url,
            "error": str(e),
            "latency_ms": elapsed_ms,
        }
