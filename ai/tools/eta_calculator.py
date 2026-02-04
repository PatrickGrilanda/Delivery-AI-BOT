from dataclasses import dataclass

from ai.services import classify_risk


@dataclass
class EtaResult:
    eta_minutes: int
    risk_level: str


class EtaCalculatorTool:
    def calculate(self, elapsed_minutes: int, sla_minutes: int = 45) -> EtaResult:
        risk_level = classify_risk(elapsed_minutes)
        eta_minutes = max(sla_minutes - elapsed_minutes, 0)
        return EtaResult(eta_minutes=eta_minutes, risk_level=risk_level)
