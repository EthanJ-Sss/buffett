import pytest
from app.core.analysis.valuation import ValuationEngine
from app.models.analysis import DCFInput


@pytest.fixture
def engine():
    return ValuationEngine()


def test_dcf_basic(engine):
    dcf_input = DCFInput(
        free_cash_flow=10_000_000_000,
        growth_rate=0.08,
        terminal_growth_rate=0.03,
        discount_rate=0.10,
        high_growth_years=10,
        shares_outstanding=15_000_000_000,
    )
    result = engine.dcf_valuation(dcf_input, current_price=190.0)
    assert result.method == "dcf"
    assert result.intrinsic_value_per_share > 0
    assert result.margin_of_safety is not None


def test_dcf_zero_fcf(engine):
    dcf_input = DCFInput(
        free_cash_flow=0,
        shares_outstanding=1_000_000_000,
    )
    result = engine.dcf_valuation(dcf_input, current_price=100.0)
    assert result.intrinsic_value_per_share == 0


def test_owner_earnings_valuation(engine):
    result = engine.owner_earnings_valuation(
        net_income=10_000_000_000,
        depreciation=2_000_000_000,
        capex=3_000_000_000,
        working_capital_change=500_000_000,
        shares_outstanding=15_000_000_000,
        current_price=190.0,
    )
    assert result.method == "owner_earnings"
    assert result.intrinsic_value_per_share > 0


def test_relative_valuation_pe(engine):
    result = engine.pe_relative_valuation(
        current_pe=28.0,
        historical_avg_pe=22.0,
        industry_avg_pe=25.0,
        current_price=190.0,
        eps=6.8,
    )
    assert result.method == "pe_relative"
    assert result.intrinsic_value_per_share is not None


def test_margin_of_safety(engine):
    mos = engine.calculate_margin_of_safety(
        intrinsic_value=200.0, current_price=150.0
    )
    assert mos == pytest.approx(25.0)


def test_margin_of_safety_overvalued(engine):
    mos = engine.calculate_margin_of_safety(
        intrinsic_value=100.0, current_price=150.0
    )
    assert mos == pytest.approx(-50.0)
