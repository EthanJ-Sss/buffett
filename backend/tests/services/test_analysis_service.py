import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.analysis_service import AnalysisService
from app.services.data_service import CompanyQuote, FinancialMetrics
from app.models.analysis import AnalysisRequest


@pytest.fixture
def mock_data_service():
    service = MagicMock()
    service.get_quote.return_value = CompanyQuote(
        ticker="AAPL",
        name="Apple Inc.",
        price=190.0,
        market_cap=3e12,
        pe_ratio=28.0,
        pb_ratio=45.0,
        dividend_yield=0.005,
        sector="Technology",
        industry="Consumer Electronics",
        currency="USD",
        exchange="NMS",
    )
    service.get_key_metrics.return_value = FinancialMetrics(
        ticker="AAPL",
        roe=150.0,
        roa=28.0,
        net_margin=25.0,
        gross_margin=44.0,
        debt_to_equity=1.8,
        current_ratio=1.0,
        free_cash_flow=110e9,
        revenue_growth=0.08,
        earnings_growth=0.10,
        capex_to_revenue=3.0,
    )
    return service


@pytest.fixture
def mock_llm_client():
    client = MagicMock()
    client.model = "gpt-4-test"
    client.chat = AsyncMock(
        return_value=MagicMock(content="AI 分析报告内容...")
    )
    return client


@pytest.fixture
def mock_db_session():
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    return session


@pytest.fixture
def analysis_service(mock_data_service, mock_llm_client):
    return AnalysisService(
        data_service=mock_data_service,
        llm_client=mock_llm_client,
        prompt_engine=MagicMock(assemble=MagicMock(return_value="system prompt")),
    )


@pytest.mark.asyncio
async def test_analyze_company(analysis_service, mock_db_session):
    async def mock_get_session():
        yield mock_db_session

    with patch("app.services.analysis_service.get_session", mock_get_session):
        request = AnalysisRequest(ticker="AAPL")
        report = await analysis_service.analyze(request)
        assert report["ticker"] == "AAPL"
        assert report["company_name"] == "Apple Inc."
        assert "scores" in report
        assert "ai_analysis" in report
        assert "valuation" in report
        assert "risks" in report
        assert report["scores"]["overall_score"] > 0
