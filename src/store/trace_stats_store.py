from typing import Dict, DefaultDict

from datamodel.trace_data import TraceData
from processing.common.llm_message import LLMMessage


class TraceStatsStore:
    _TRACE_STATS: Dict[str, TraceData] = {}


    def get_statistics(self, trace_id:str) -> TraceData:
        return self._TRACE_STATS[trace_id]

    def record_message_in_trace(self, trace_id:str, llm_message:LLMMessage) -> None:
        stats = self._TRACE_STATS.setdefault(trace_id,TraceData(trace_id=trace_id))
        stats.add_message(llm_message)
