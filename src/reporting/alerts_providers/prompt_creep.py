from typing import List, Dict, Any
from math import log

import numpy as np

from reporting.alerts_provider import AlertProvider
from reporting.trace_message import TraceMessage


class PromptCreep (AlertProvider):

    def _occ_share(self,occ: int, tok: int) -> float:
        # guard against zeros
        o = max(occ, 1)
        t = max(tok, 1)
        lo = log(o)
        lt = log(t)
        denom = lo + lt
        return lo / denom if denom > 0 else 0.5  # neutral if both ~1

    def _driver_label(self,share: float) -> str:
        if share >= 0.60:
            return "frequency-driven"
        if share <= 0.40:
            return "length-driven"
        return "mixed"

    def generate_alerts(self, messages: list[TraceMessage]) -> list[dict]:
        alerts = []

        rows: List[Dict[str, Any]] = []
        for m in messages:
            impact = m.token_count * m.occurrences
            share = self._occ_share(m.occurrences, m.token_count)
            rows.append({
                "type": m.type,
                "token_count": m.token_count,
                "occurrences": m.occurrences,
                "impact": impact,
                "occ_share": share,
                "driver": self._driver_label(share),
                "content": m.content
            })

        # If empty, return trivial summary
        if not rows:
            return alerts

        # Aggregate impact stats
        impacts = [m.token_count * m.occurrences for m in messages]
        total_impact = int(sum(impacts))
        med = float(np.median(impacts))
        p99 = float(np.percentile(impacts, 99))

        # Alerts: top-tail by impact (>= p99). You can add extra guards if you like.
        abnormal_rows = [r for r in rows if float(r["impact"]) >= p99]
        # Sort alerts by impact desc
        abnormal_rows.sort(key=lambda r: r["impact"], reverse=True)

        # (Optional) include impact share of total for extra context
        for r in abnormal_rows:
            r["impact_share"] = r["impact"] / total_impact if total_impact > 0 else 0.0

        abnormal_messages = [m for m in messages if m.token_count * m.occurrences >= p99]
        for abnormal_message in abnormal_messages:
            short_content = abnormal_message.content[:200]
            if len(abnormal_message.content)>200:
                short_content+="..."

            alerts.append(
                {
                    "AlertType": "High token impact",
                    "MessageType": abnormal_message.type,
                    "Recommendation": "Proxy the tool call to use a single ",
                    "PromptOccurrences": abnormal_message.occurrences,
                    "TokenCount": abnormal_message.token_count,
                    "TokenImpact": abnormal_message.token_count * abnormal_message.occurrences,
                    "MedianTokenImpact": med,
                    "Content": short_content
                })

        return alerts

