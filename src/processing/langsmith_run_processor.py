import json

from langsmith import Client

from processing.extraction.langsmith_message_extraction import extract_messages_from_langsmith_inputs
from store.trace_stats_store import TraceStatsStore


class LangsmithTraceProcessor:

    def __init__(self, store:TraceStatsStore, api_key:str):

        self.store = store
        self.api_key = api_key
        self.client = Client(api_key=api_key)


    def process_trace(self, trace_id:str, project_id: str = "", project_name:str  = ""):

        total_msgs = 0
        if project_id:
            runs = self.client.list_runs(project_id=project_id, trace_id=trace_id)
        else:
            runs = self.client.list_runs(project_name=project_name, trace_id=trace_id)

        for run in runs:
            if not run.inputs:
                continue
            for message in extract_messages_from_langsmith_inputs(run.inputs):
                self.store.record_message_in_trace(trace_id,message)
                total_msgs += 1

        stats = self.store.get_statistics(trace_id)

        return stats