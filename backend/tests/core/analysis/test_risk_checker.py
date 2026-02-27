import pytest
from app.core.analysis.risk_checker import RiskChecker
from app.services.data_service import FinancialMetrics


def test_check_excessive_debt():
    checker = RiskChecker()
    metrics = FinancialMetrics(
        ticker="TEST", roe=10.0, roa=5.0, net_margin=10.0,
        gross_margin=30.0, debt_to_equity=2.0, current_ratio=0.8,
        free_cash_flow=-100, revenue_growth=-0.05,
        earnings_growth=-0.1, capex_to_revenue=60.0,
    )
    risks = checker.check_all(metrics)
    triggered = [r for r in risks if r.triggered]
    assert len(triggered) >= 2  # excessive debt + negative FCF at minimum
