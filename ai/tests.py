from django.test import TestCase

from ai.tools.eta_calculator import EtaCalculatorTool


class EtaCalculatorToolTest(TestCase):
    def test_risk_levels(self):
        tool = EtaCalculatorTool()
        result_normal = tool.calculate(elapsed_minutes=10)
        result_risk = tool.calculate(elapsed_minutes=40)
        result_delayed = tool.calculate(elapsed_minutes=50)

        self.assertEqual(result_normal.risk_level, "normal")
        self.assertEqual(result_risk.risk_level, "risk")
        self.assertEqual(result_delayed.risk_level, "delayed")
