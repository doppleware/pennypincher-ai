# trace_statistics.py  (already in your project; ensure these exist)

import json
from typing import Any, List, Iterable

from processing.common.llm_message import LLMMessage

_LC_TYPE_MAP = {
    "SystemMessage": "system",
    "HumanMessage": "human",
    "AIMessage": "ai",
    "ToolMessage": "tool",
}

def _infer_type_from_id(id_field: Any) -> str:
    # id like ["langchain","schema","messages","SystemMessage"]
    if isinstance(id_field, list) and id_field:
        last = str(id_field[-1])
        return _LC_TYPE_MAP.get(last, last.lower())
    return ""


def _extract_langchain_constructors(msgs: Any) -> List[LLMMessage]:
    """
    messages: [ [ {id, kwargs{content,type}, ...}, ... ] ]  OR  [ {id, kwargs{...}}, ... ]
    """
    out: List[LLMMessage] = []
    if not isinstance(msgs, list):
        return out
    inner: Iterable[Any] = msgs[0] if (msgs and isinstance(msgs[0], list)) else msgs
    for node in inner:
        if not isinstance(node, dict):
            continue
        kwargs = node.get("kwargs", {})
        content = normalize_text(kwargs.get("content"))
        mtype = (kwargs.get("type") or _infer_type_from_id(node.get("id")) or "").strip()
        out.append(LLMMessage(content=content,type=mtype))
    return out


def extract_simple_list(msgs: Any) -> List[LLMMessage]:
    """messages: [ {content: <str|list|dict>, type?: str, ...}, ... ]"""
    out: List[LLMMessage] = []
    if not isinstance(msgs, list):
        return out
    for m in msgs:
        if not isinstance(m, dict) or "content" not in m:
            continue
        content = normalize_text(m.get("content"))
        # type priority: explicit m["type"] if present
        mtype = (m.get("type") or "").strip()
        out.append(LLMMessage(content=content,type=mtype))
    return out

def normalize_text(value: Any) -> str:
    """Coerce message content into a plain string."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: List[str] = []
        for p in value:
            # Prefer text parts
            if isinstance(p, dict) and p.get("type") == "text" and isinstance(p.get("text"), str):
                parts.append(p["text"])
            else:
                # keep structure so we don't lose info
                parts.append(json.dumps(p, ensure_ascii=False))
        return "\n".join(parts)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return "" if value is None else str(value)