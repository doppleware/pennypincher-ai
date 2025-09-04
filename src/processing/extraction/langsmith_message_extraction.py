# message_extractors.py
from __future__ import annotations

from typing import Any, List

from processing.common.llm_message import LLMMessage
from processing.extraction.common import extract_simple_list, _extract_langchain_constructors


# Map last component of LC id to our types



def extract_messages_from_langsmith_inputs(inputs: Any) -> List[LLMMessage]:
    """
    inputs: SDK Run.inputs (often dict). Returns list[(content, type)].
    Supports:
      - simple list of {content, type}
      - LC constructors
      - content parts list/dicts (normalized to text)
    """
    out: List[LLMMessage] = []
    if not isinstance(inputs, dict):
        return out

    msgs = inputs.get("messages")
    if msgs is None:
        return out

    simple = extract_simple_list(msgs)
    if simple:
        return simple

    return _extract_langchain_constructors(msgs)