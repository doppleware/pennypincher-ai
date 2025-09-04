# stats_models.py
from typing import Any
import hashlib
import tiktoken

from processing.extraction.common import normalize_text


# If you want exact LLM token counts, plug in a tokenizer here (e.g., tiktoken).
def count_tokens(text: Any) -> int:
    s = normalize_text(text)
    tokens = tiktoken.get_encoding("cl100k_base").encode(s)
    return len(tokens)

def hash_message(content: Any, msg_type: str) -> str:
    s = normalize_text(content)
    h = hashlib.sha256()
    h.update(f"{msg_type}:{s}".encode("utf-8", errors="replace"))
    return h.hexdigest()






