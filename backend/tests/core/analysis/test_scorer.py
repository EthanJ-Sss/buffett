import pytest
from app.core.analysis.scorer import CompanyScorer
from app.services.data_service import FinancialMetrics, CompanyQuote


@pytest.fixture
def sample_quote():
    return CompanyQuote(
        ticker="AAPL", name="Apple Inc.", price=190.0,
        market_cap=3_000_000_000_000, pe_ratio=28.0, pb_ratio=45.0,
        dividend_yield=0.005, sector="Technology", industry="Consumer Electronics",
        currency="USD", exchange="NMS",
    )


@pytest.fixture
def sample_metrics():
    return FinancialMetrics(
        ticker="AAPL", roe=150.0, roa=28.0, net_margin=25.0,
        gross_margin=44.0, debt_to_equity=1.8, current_ratio=1.0,
        free_cash_flow=110_000_000_000, revenue_growth=0.08,
        earnings_growth=0.10, capex_to_revenue=3.0,
    )


@pytest.fixture
def scorer():
    return CompanyScorer()


def test_score_business_quality(scorer, sample_quote, sample_metrics):
    result = scorer.score_business_quality(sample_quote, sample_metrics)
    assert 0 <= result.score <= 100
    assert result.dimension == "business_quality"
    assert len(result.criteria) > 0


def test_score_financial_health(scorer, sample_quote, sample_metrics):
    result = scorer.score_financial_health(sample_metrics)
    assert 0 <= result.score <= 100
    assert result.dimension == "financial_health"


def test_score_overall(scorer, sample_quote, sample_metrics):
    overall = scorer.score_overall(sample_quote, sample_metrics)
    assert 0 <= overall.overall_score <= 100
    assert len(overall.dimensions) == 4
    total_weight = sum(d.weight for d in overall.dimensions)
    assert abs(total_weight - 1.0) < 0.01
