import socket
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    api_key: str = "dev-key"
    webhook_url: Optional[str] = None
    alert_cooldown_seconds: int = 300
    check_timeout_seconds: int = 5

    class Config:
        env_file = ".env"


settings = Settings()
app = FastAPI(title="AutoOps Monitor API", version="1.0.0")

# Armazenamento em memória (pronto para evoluir para PostgreSQL)
AGENTS: Dict[str, dict] = {}
ALERTS: List[dict] = []


def verify_api_key(x_api_key: Optional[str] = Header(default=None)):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")


class HeartbeatPayload(BaseModel):
    host_name: str
    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    disk_percent: float = Field(ge=0, le=100)
    uptime_seconds: int = Field(ge=0)


class TcpCheckPayload(BaseModel):
    host: str
    port: int = Field(ge=1, le=65535)


async def send_webhook(title: str, message: str, severity: str = "WARNING"):
    alert = {
        "title": title,
        "message": message,
        "severity": severity,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    ALERTS.append(alert)

    if not settings.webhook_url:
        return

    async with httpx.AsyncClient(timeout=settings.check_timeout_seconds) as client:
        try:
            await client.post(
                settings.webhook_url,
                json={"content": f"**[{severity}] {title}**\n{message}"},
            )
        except httpx.HTTPError:
            pass


@app.get("/health")
def health():
    return {"status": "ok", "service": "autoops-monitor", "env": settings.app_env}


@app.post("/api/v1/agents/heartbeat", dependencies=[Depends(verify_api_key)])
async def receive_heartbeat(payload: HeartbeatPayload):
    AGENTS[payload.host_name] = {
        **payload.model_dump(),
        "last_seen": datetime.now(timezone.utc).isoformat(),
    }

    if payload.cpu_percent >= 90 or payload.memory_percent >= 90 or payload.disk_percent >= 90:
        await send_webhook(
            title=f"High resource usage on {payload.host_name}",
            message=(
                f"CPU: {payload.cpu_percent}% | "
                f"RAM: {payload.memory_percent}% | "
                f"Disk: {payload.disk_percent}%"
            ),
            severity="CRITICAL",
        )

    return {"status": "received", "host_name": payload.host_name}


@app.get("/api/v1/agents", dependencies=[Depends(verify_api_key)])
def list_agents():
    return {"data": list(AGENTS.values())}


@app.post("/api/v1/checks/tcp", dependencies=[Depends(verify_api_key)])
def check_tcp(payload: TcpCheckPayload):
    start = time.perf_counter()
    try:
        with socket.create_connection(
            (payload.host, payload.port), timeout=settings.check_timeout_seconds
        ):
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "host": payload.host,
                "port": payload.port,
                "reachable": True,
                "latency_ms": latency_ms,
            }
    except OSError as exc:
        return {
            "host": payload.host,
            "port": payload.port,
            "reachable": False,
            "error": str(exc),
        }


@app.get("/api/v1/alerts", dependencies=[Depends(verify_api_key)])
def list_alerts():
    return {"data": ALERTS[-50:]}


@app.post("/api/v1/alerts/test-webhook", dependencies=[Depends(verify_api_key)])
async def test_webhook():
    await send_webhook(
        title="AutoOps Test Alert",
        message="Webhook integration is working properly.",
        severity="INFO",
    )
    return {"status": "sent"}
