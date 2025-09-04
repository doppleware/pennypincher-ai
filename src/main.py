# server.py
import asyncio
import json
import logging
from contextlib import asynccontextmanager
from http.client import HTTPException
from signal import signal
from typing import Optional, Protocol

import anyio
import grpc
from fastapi import FastAPI, Body
import uvicorn

from grpc_health.v1 import health, health_pb2_grpc, health_pb2
from grpc_reflection.v1alpha import reflection
from langsmith import Client
from opentelemetry.proto.collector.trace.v1 import trace_service_pb2 as trace_pb2
from opentelemetry.proto.collector.trace.v1 import trace_service_pb2_grpc as trace_grpc
from starlette.datastructures import State

from processing.langsmith_run_processor import LangsmithTraceProcessor
from processing.otel_trace_processor import OTELTraceProcessor
from reporting.alerts_providers.prompt_creep import PromptCreep
from reporting.report_renderer import ReportRenderer
from store.trace_stats_store import TraceStatsStore
# the object-based registry

class HasState(Protocol):
    state: State

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    app.state.store=TraceStatsStore()
    yield

    # --------------------- HTTP ---------------------
app = FastAPI(title="OTLP Sidecar HTTP API", version="0.2.0", lifespan=lifespan)


# --------------------- gRPC ---------------------
async def start_grpc_server(
    bind: str = "0.0.0.0:4317",
    plaintext: bool = True,
    cert_chain: Optional[str] = None,
    private_key: Optional[str] = None,
) -> grpc.aio.Server:
    opts = [
        ("grpc.max_receive_message_length", 64 * 1024 * 1024),
        ("grpc.max_send_message_length", 64 * 1024 * 1024),
        ("grpc.http2.max_pings_without_data", 0),
    ]
    server = grpc.aio.server(options=opts)
    store = TraceStatsStore()
    trace_grpc.add_TraceServiceServicer_to_server(OTELTraceProcessor(store), server)

    health_svc = health.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(health_svc, server)
    service_names = (
        trace_pb2.DESCRIPTOR.services_by_name["TraceService"].full_name,
        health_pb2.DESCRIPTOR.services_by_name["Health"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(service_names, server)

    if plaintext:
        server.add_insecure_port(bind)
    else:
        assert cert_chain and private_key, "TLS selected but cert/key not provided"
        with open(cert_chain, "rb") as f:
            cert = f.read()
        with open(private_key, "rb") as f:
            key = f.read()
        creds = grpc.ssl_server_credentials(((key, cert),))
        server.add_secure_port(bind, creds)

    await server.start()
    logging.info("gRPC OTLP listening on %s (plaintext=%s)", bind, plaintext)
    return server


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.post("/import-langsmith-trace")
async def import_langsmith_trace(
    body: dict = Body(
        ...,
        example={
            "api_key": "ls_xxx",
            "project_name": "my-project",
            "trace_id": "uuid-here"
        },
    )
):
    project_name = body.get("project_name")
    trace_id = body.get("trace_id")
    api_key = body.get("api_key")
    project_id = body.get("project_id")

    if not project_name or not trace_id:
        raise HTTPException(status_code=400, detail="project_name and trace_id are required")


    # run blocking code in a thread
    def _collect():
        processor = LangsmithTraceProcessor(app.state.store,api_key=api_key)
        stats = processor.process_trace(trace_id=trace_id,project_id=project_id,project_name=project_name)
        report = ReportRenderer()
        report.register_alert_provider(PromptCreep())
        return report.render_report(stats)

    return await anyio.to_thread.run_sync(_collect)

@app.get("/trace-stats/{trace_id}")
async def trace_stats(trace_id: str):
    """
    Returns the object-based TraceStatistics summary for a given trace.
    """
    store:TraceStatsStore = app.state.store
    stats = store.get_statistics(trace_id)
    if not stats:
        return {"trace_id": trace_id, "total_unique": 0, "messages": []}
    return stats.summary()

async def start_http_server(host: str = "0.0.0.0", port: int = 8080) -> uvicorn.Server:
    config = uvicorn.Config(app, host=host, port=port, log_level="info")
    server = uvicorn.Server(config)
    asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.01)
    logging.info("HTTP listening on %s:%d", host, port)
    return server

# --------------------- Orchestration ---------------------
async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    shutdown_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig_name in ("SIGINT", "SIGTERM"):
        try:
            sig = getattr(signal, sig_name)
            loop.add_signal_handler(sig, lambda: shutdown_event.set())
            # or: loop.add_signal_handler(sig, functools.partial(shutdown_event.set))
        except Exception:
            pass

    grpc_server = await start_grpc_server("0.0.0.0:4317", plaintext=True)
    http_server = await start_http_server("0.0.0.0", 8087)

    try:
        await shutdown_event.wait()
    finally:
        logging.info("Shutting down...")
        if http_server:
            http_server.should_exit = True
        await grpc_server.stop(grace=5)
        await asyncio.sleep(0.1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass