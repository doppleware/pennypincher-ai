# trace_service.py
import json
from typing import Any, Dict

from opentelemetry.proto.collector.trace.v1 import trace_service_pb2_grpc as trace_grpc
from opentelemetry.proto.collector.trace.v1 import trace_service_pb2 as trace_pb2

from processing.extraction.otel_message_extraction import extract_messages_from_otel_attr
from store.trace_stats_store import TraceStatsStore

# Global registry: trace_id -> TraceStatistics

def bytes_hex(b: bytes | None) -> str:
    return b.hex() if b else ""

# def _extract_messages_from_inputs_payload(raw: str) -> list[tuple[str, str]]:
#     """Return list of (content, type) from the double-encoded 'inputs' JSON."""
#     out: list[tuple[str, str]] = []
#     try:
#         outer = json.loads(raw)
#     except Exception:
#         return out
#
#     inputs = outer.get("inputs")
#     if inputs is None:
#         return out
#
#     if isinstance(inputs, str):
#         try:
#             inner = json.loads(inputs)
#         except Exception:
#             return out
#     elif isinstance(inputs, dict):
#         inner = inputs
#     else:
#         return out
#
#     msgs = inner.get("messages")
#     if not isinstance(msgs, list):
#         return out
#
#     for m in msgs:
#         if isinstance(m, dict):
#             content = m.get("content") or ""
#             mtype = m.get("type") or ""
#             out.append((content, mtype))
#     return out

def iter_spans(req: trace_pb2.ExportTraceServiceRequest):
    for rs in req.resource_spans:
        for sscope in rs.scope_spans:
            for span in sscope.spans:
                yield bytes_hex(span.trace_id), span

class OTELTraceProcessor(trace_grpc.TraceServiceServicer):

    def __init__(self, store: TraceStatsStore):

        self.store = store

    async def Export(self, request: trace_pb2.ExportTraceServiceRequest, context):
        for trace_id_hex, span in iter_spans(request):
            # span.attributes -> dict
            attr_map: Dict[str, Any] = {}
            for kv in span.attributes:
                which = kv.value.WhichOneof("value")
                if which:
                    attr_map[kv.key] = getattr(kv.value, which)

            raw_input = attr_map.get("traceloop.entity.input")
            if isinstance(raw_input, str):
                messages = extract_messages_from_otel_attr(raw_input)
                for message in messages:
                    self.store.record_message_in_trace(trace_id_hex, message)

        return trace_pb2.ExportTraceServiceResponse()

