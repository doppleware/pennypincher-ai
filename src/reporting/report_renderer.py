from datamodel.trace_data import TraceData
from reporting.alerts_provider import AlertProvider


class ReportRenderer:
    _alert_providers:list[AlertProvider] =[]

    def register_alert_provider(self, provider:AlertProvider)->None:
        self._alert_providers.append(provider)

    def render_report(self, trace_data:TraceData):

        messages = trace_data.all_messages()
        alerts = [alert
                  for provider in self._alert_providers
                  for alert in provider.generate_alerts(messages)]

        return {
            "trace_id": trace_data.trace_id,
            "alerts": alerts,
        }