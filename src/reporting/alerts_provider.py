from abc import ABC, abstractmethod

from reporting.trace_message import TraceMessage


class AlertProvider(ABC):

    @abstractmethod
    def generate_alerts(self, messages: list[TraceMessage]) -> list[dict]:
        ...

