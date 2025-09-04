from dataclasses import dataclass


@dataclass
class TraceMessage:
    type: str
    content: str
    token_count: int
    occurrences: int = 0

    def increment(self):
        self.occurrences += 1
