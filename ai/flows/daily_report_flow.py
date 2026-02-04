from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from ai.tools.report import ReportTool


@dataclass
class DailyReportResult:
    date: str
    orders_total: int
    events_total: int
    by_status: list[dict]


class DailyReportFlow:
    def __init__(self, target_date: date):
        self.target_date = target_date
        self.report_tool = ReportTool()
        self._report = {}

    def run(self) -> DailyReportResult:
        self.load_day_data()
        self.aggregate_metrics()
        self.build_summary()
        return self.finalize()

    def load_day_data(self) -> None:
        self._report = self.report_tool.build_daily_report(self.target_date)

    def aggregate_metrics(self) -> None:
        return None

    def build_summary(self) -> None:
        return None

    def finalize(self) -> DailyReportResult:
        return DailyReportResult(**self._report)
