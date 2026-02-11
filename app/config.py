from pydantic import BaseModel
import os


class Settings(BaseModel):
    service_name: str = os.getenv("SERVICE_NAME", "health-monitor")
    version: str = os.getenv("VERSION", "0.1.0")

    # Optional dependency to demonstrate readiness checks
    dependency_url: str = os.getenv("DEPENDENCY_URL", "")  # e.g. "https://example.com/health"
    readiness_timeout_seconds: float = float(os.getenv("READINESS_TIMEOUT_SECONDS", "1.5"))


settings = Settings()
