import json
from typing import List, Tuple

from processing.common.llm_message import LLMMessage
from processing.extraction.langsmith_message_extraction import extract_simple_list, _extract_langchain_constructors


def extract_messages_from_otel_attr(raw: str) -> List[LLMMessage]:
    """
    raw: JSON string like {"inputs": <string|object>} (double-encoded ok).
    Returns list[(content, type)].
    """
    out: List[LLMMessage] = []
    try:
        outer = json.loads(raw)
    except Exception:
        return out

    inputs = outer.get("inputs")
    if inputs is None:
        return out

    # If inputs is string, try to parse second time
    if isinstance(inputs, str):
        try:
            inputs = json.loads(inputs)
        except Exception:
            return out

    if not isinstance(inputs, dict):
        return out

    msgs = inputs.get("messages")
    if msgs is None:
        return out

    # Prefer simple list first (covers your new sample)
    simple = extract_simple_list(msgs)
    if simple:
        return simple

    # Fallback to LC constructors
    return _extract_langchain_constructors(msgs)
