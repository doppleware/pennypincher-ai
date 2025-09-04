from dataclasses import dataclass


@dataclass(frozen=True)
class LLMMessage:
    content:str
    type:str