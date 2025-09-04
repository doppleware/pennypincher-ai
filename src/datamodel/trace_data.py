from dataclasses import dataclass, field
from typing import Dict

from processing.common.llm_message import LLMMessage
from reporting.trace_message import TraceMessage
from reporting.trace_statistics import hash_message, count_tokens


@dataclass
class TraceData:
    trace_id: str
    messages: Dict[str, TraceMessage] = field(default_factory=dict)  # hash -> TraceMessage

    def all_messages(self):
        return [m for k,m in  self.messages.items()]

    def add_message(self, message: LLMMessage) -> None:
        key = hash_message(message.content, message.type)
        if key not in self.messages:
            self.messages[key] = TraceMessage(
                type=message.type,
                content=message.content,
                token_count=count_tokens(message.content),
                occurrences=0,
            )
        self.messages[key].increment()
