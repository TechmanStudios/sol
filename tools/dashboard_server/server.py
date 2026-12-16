"""
SOL Live Dashboard Web Server
=============================
Receives OpenTelemetry spans and metrics, buffers them, and streams them
via WebSockets to the web dashboard client. Serves both the live telemetry
dashboard (`/`) and curated static dashboards (`/dashboards/{name}`).

Cloud Run Scale-to-Zero Ready:
  - Binds `HOST` (default `127.0.0.1` locally, `0.0.0.0` in Cloud Run) and `PORT` (`8080` in Cloud Run).
  - Exposes `GET /healthz` for Cloud Run startup and liveness probes.
  - Auto-pauses the 5 Hz simulation loop after `SOL_IDLE_PAUSE_SEC` (default 300s) with zero
    active WebSocket connections so Cloud Run throttles CPU to 0 and scales to 0 instances ($0 idle).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

# Add sol-core to path to enable standalone engine execution
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CORE_DIR = str(ROOT_DIR / "tools" / "sol-core")
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("sol.dashboard_server")

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    yield
    global standalone_active, standalone_task
    standalone_active = False
    task = standalone_task
    standalone_task = None
    if task is not None and not task.done():
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="SOL Live Manifold Telemetry Dashboard", lifespan=_lifespan)

STATIC_DIR = Path(__file__).resolve().parent

# Strict allowlist of curated HTML views served under /dashboards/{name}
CURATED_DASHBOARDS: dict[str, Path] = {
    "live": STATIC_DIR / "dashboard.html",
    "dashboard.html": STATIC_DIR / "dashboard.html",
    "v3.8": ROOT_DIR / "sol_dashboard_v3_8_agentic.html",
    "v3_8": ROOT_DIR / "sol_dashboard_v3_8_agentic.html",
    "sol_dashboard_v3_8_agentic.html": ROOT_DIR / "sol_dashboard_v3_8_agentic.html",
    "v3.7": ROOT_DIR / "sol_dashboard_v3_7_2.html",
    "v3.7.2": ROOT_DIR / "sol_dashboard_v3_7_2.html",
    "v3_7_2": ROOT_DIR / "sol_dashboard_v3_7_2.html",
    "sol_dashboard_v3_7_2.html": ROOT_DIR / "sol_dashboard_v3_7_2.html",
    "combined": ROOT_DIR / "sol_dashboard_v3_combined.html",
    "v3_combined": ROOT_DIR / "sol_dashboard_v3_combined.html",
    "sol_dashboard_v3_combined.html": ROOT_DIR / "sol_dashboard_v3_combined.html",
    "agent-architecture": ROOT_DIR / "sol_agent_architecture_graph.html",
    "sol_agent_architecture_graph.html": ROOT_DIR / "sol_agent_architecture_graph.html",
    "micro-architecture": ROOT_DIR / "sol_micro_architecture_graph.html",
    "sol_micro_architecture_graph.html": ROOT_DIR / "sol_micro_architecture_graph.html",
}

# Global buffers
SPANS_BUFFER: list[dict] = []
METRICS_HISTORY: dict[str, list[dict]] = {}
MAX_BUFFER_SIZE = 2000

# Standalone simulation & idle scale-to-zero state
IDLE_PAUSE_SEC = float(
    os.environ.get("SOL_IDLE_PAUSE_SEC")
    or os.environ.get("SOL_DASHBOARD_IDLE_PAUSE_SEC")
    or "300"
)
STANDALONE_ON_CONNECT = os.environ.get(
    "SOL_STANDALONE_ON_CONNECT", "true"
).strip().lower() in {"1", "true", "yes"}
standalone_engine = None
standalone_task: asyncio.Task | None = None
standalone_active = False
auto_paused = False
last_activity_ts = time.monotonic()


def touch_activity(now_monotonic: float | None = None) -> None:
    """Record client interaction timestamp for idle auto-pause tracking."""
    global last_activity_ts
    last_activity_ts = (
        now_monotonic if now_monotonic is not None else time.monotonic()
    )


def should_auto_pause(
    now_monotonic: float | None = None,
    *,
    idle_timeout_sec: float | None = None,
) -> bool:
    """Return True when no WebSocket clients are connected and idle timeout elapsed."""
    now = now_monotonic if now_monotonic is not None else time.monotonic()
    threshold = (
        idle_timeout_sec if idle_timeout_sec is not None else IDLE_PAUSE_SEC
    )
    return len(manager.active_connections) == 0 and (now - last_activity_ts) >= threshold


async def pause_standalone_if_idle(
    now_monotonic: float | None = None,
    *,
    idle_timeout_sec: float | None = None,
) -> bool:
    """Cancel standalone simulation if idle with zero active connections."""
    global standalone_active, standalone_task, auto_paused
    if not standalone_active:
        return False
    if not should_auto_pause(now_monotonic, idle_timeout_sec=idle_timeout_sec):
        return False

    standalone_active = False
    auto_paused = True
    task = standalone_task
    standalone_task = None
    if task is not None and not task.done():
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    logger.info(
        "Standalone simulation auto-paused due to inactivity (scale-to-zero ready)."
    )
    return True


def _buffer_spans(spans: list[dict]) -> list[dict]:
    new_spans = []
    for span in spans:
        SPANS_BUFFER.append(span)
        if len(SPANS_BUFFER) > MAX_BUFFER_SIZE:
            SPANS_BUFFER.pop(0)
        new_spans.append(span)
    return new_spans


def _buffer_metrics(metrics_list: list[dict]) -> list[dict]:
    new_metrics = []
    for metric in metrics_list:
        name = metric["name"]
        if name not in METRICS_HISTORY:
            METRICS_HISTORY[name] = []
        for pt in metric.get("data_points", []):
            pt_data = {
                "time": pt.get("time_unix_nano", 0) / 1e9,
                "value": pt.get("value", 0.0),
                "attributes": pt.get("attributes", {}),
            }
            METRICS_HISTORY[name].append(pt_data)
            if len(METRICS_HISTORY[name]) > MAX_BUFFER_SIZE:
                METRICS_HISTORY[name].pop(0)
            new_metrics.append({"name": name, "point": pt_data})
    return new_metrics


def _schedule_broadcast(new_spans: list[dict], new_metrics: list[dict]) -> None:
    if not (new_spans or new_metrics) or not manager.active_connections:
        return
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(
            manager.broadcast(
                {
                    "type": "telemetry",
                    "spans": new_spans,
                    "metrics": new_metrics,
                }
            )
        )
    except RuntimeError:
        pass


def _on_local_spans(spans: list[dict[str, Any]]) -> None:
    added = _buffer_spans(spans)
    _schedule_broadcast(added, [])


def _on_local_metrics(metrics_list: list[dict[str, Any]]) -> None:
    added = _buffer_metrics(metrics_list)
    _schedule_broadcast([], added)


def get_standalone_engine():
    global standalone_engine
    if standalone_engine is None:
        try:
            import telemetry
            from sol_engine import SOLEngine

            os.environ["SOL_TELEMETRY_ENABLED"] = "true"
            telemetry.register_local_sink(_on_local_spans, _on_local_metrics)
            telemetry.init_telemetry("sol-standalone")
            standalone_engine = SOLEngine.from_default_graph()
            logger.info("Standalone SOLEngine loaded successfully.")
        except Exception as e:
            logger.error("Failed to initialize standalone engine: %s", e)
    return standalone_engine


def _ensure_simulation_running() -> None:
    global standalone_active, standalone_task, auto_paused
    if not standalone_active or standalone_task is None or standalone_task.done():
        standalone_active = True
        auto_paused = False
        standalone_task = asyncio.create_task(standalone_simulation_loop())


async def standalone_simulation_loop():
    global standalone_active, standalone_task, auto_paused
    logger.info("Standalone simulation loop started.")
    engine = get_standalone_engine()
    if not engine:
        logger.error("Could not run standalone loop: engine not initialized.")
        standalone_active = False
        return

    try:
        while standalone_active:
            if should_auto_pause():
                standalone_active = False
                auto_paused = True
                standalone_task = None
                logger.info(
                    "Standalone simulation auto-paused after %.0fs idle with 0 clients.",
                    IDLE_PAUSE_SEC,
                )
                return

            engine.step()
            await asyncio.sleep(0.2)
    except asyncio.CancelledError:
        logger.info("Standalone simulation loop cancelled.")
    except Exception as e:
        logger.error("Error in standalone simulation loop: %s", e)
        standalone_active = False


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        touch_activity()
        if auto_paused or (STANDALONE_ON_CONNECT and not standalone_active):
            _ensure_simulation_running()
        try:
            await websocket.send_json(
                {
                    "type": "init",
                    "spans": SPANS_BUFFER,
                    "metrics": METRICS_HISTORY,
                }
            )
        except Exception as e:
            logger.error("Error seeding WebSocket connection: %s", e)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        touch_activity()

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()


class TelemetryPayload(BaseModel):
    spans: list[dict] = []
    metrics: list[dict] = []


class InjectRequest(BaseModel):
    label: str
    amount: float


@app.get("/healthz")
async def healthz():
    idle_sec = max(0.0, time.monotonic() - last_activity_ts)
    return {
        "status": "ok",
        "standalone_active": standalone_active,
        "auto_paused": auto_paused,
        "active_connections": len(manager.active_connections),
        "idle_seconds": round(idle_sec, 2),
    }


@app.post("/api/telemetry")
async def receive_telemetry(payload: TelemetryPayload):
    new_spans = _buffer_spans(payload.spans)
    new_metrics = _buffer_metrics(payload.metrics)

    if new_spans or new_metrics:
        await manager.broadcast(
            {
                "type": "telemetry",
                "spans": new_spans,
                "metrics": new_metrics,
            }
        )

    return {"status": "ok"}


@app.post("/api/inject")
async def trigger_inject(req: InjectRequest):
    touch_activity()
    engine = get_standalone_engine()
    if not engine:
        return {"status": "error", "message": "Failed to get engine"}

    success = engine.inject(req.label, req.amount)
    logger.info(
        "Injecting %s to '%s' -> success: %s", req.amount, req.label, success
    )
    _ensure_simulation_running()
    return {"status": "ok", "success": success}


@app.get("/dashboards")
async def list_dashboards():
    available = {}
    for alias, path in CURATED_DASHBOARDS.items():
        if "." not in alias or alias.startswith("v3"):
            available[alias] = {
                "file": path.name,
                "exists": path.exists(),
                "url": f"/dashboards/{alias}",
            }
    return {"dashboards": available}


@app.get("/dashboards/{name}")
async def get_named_dashboard(name: str):
    target = CURATED_DASHBOARDS.get(name)
    if target is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown dashboard view '{name}'. Check GET /dashboards for valid aliases.",
        )
    if not target.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Dashboard file '{target.name}' is not present in this deployment.",
        )
    return FileResponse(target, media_type="text/html")


@app.get("/")
async def get_dashboard():
    dashboard_file = STATIC_DIR / "dashboard.html"
    if not dashboard_file.exists():
        return HTMLResponse(
            "<h1>SOL Dashboard File Not Found</h1><p>Ensure dashboard.html is created.</p>",
            status_code=404,
        )
    return FileResponse(dashboard_file)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            touch_activity()
            try:
                msg = json.loads(data)
                if msg.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                elif msg.get("type") == "resume":
                    _ensure_simulation_running()
                    await websocket.send_json(
                        {"type": "status", "standalone_active": standalone_active}
                    )
            except Exception as e:
                logger.error("Error parsing websocket message: %s", e)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


def build_arg_parser() -> argparse.ArgumentParser:
    default_host = os.environ.get("HOST", "127.0.0.1")
    default_port = int(os.environ.get("PORT", "8000"))
    parser = argparse.ArgumentParser(
        description="SOL Live Telemetry Dashboard Server"
    )
    parser.add_argument(
        "--host", default=default_host, help="Host address to bind to"
    )
    parser.add_argument(
        "--port", type=int, default=default_port, help="Port to run the server on"
    )
    return parser


def main():
    args = build_arg_parser().parse_args()
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("Starting SOL Dashboard server at http://%s:%s", args.host, args.port)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
