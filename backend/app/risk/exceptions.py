from typing import List


class RiskCheckFailed(Exception):
    def __init__(self, reason: str, details: dict | None = None):
        super().__init__(reason)
        self.reason = reason
        self.details = details or {}


class AggregateRiskException(Exception):
    def __init__(self, failures: List[RiskCheckFailed]):
        self.failures = failures
        messages = "; ".join(f"{f.reason}: {f.details}" for f in failures)
        super().__init__(messages)
