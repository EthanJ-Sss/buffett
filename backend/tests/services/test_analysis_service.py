import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.analysis_service import AnalysisService
from app.models.analysis import AnalysisRequest


@pytest.fixture
def mock_data_service():
    service = MagicMock()
    quote_mock = MagicMock()
    quote_mock.ticker = "AAPL"
    quote_mock.name = "Apple Inc."
    quote_mock.price = 190.0
    quote_mock.market_cap = 3e12
    quote_mock.pe_ratio = 28.0
    quote_mock.pb_ratio = 45.0
    quote_mock.dividend_yield = 0.005
    quote_mock.sector = "Technology"
    quote_mock.industry = "Consumer Electronics"
    quote_mock.currency = "USD"
    quote_mock.exchange = "NMS"
    service.get_quote.return_value = quote_mock

    metrics_mock = MagicMock()
    metrics_mock.ticker = "AAPL"
    metrics_mock.roe = 150.0
    metrics_mock.roa = 28.0
    metrics_mock.net_margin = 25.0
    metrics_mock.gross_margin = 44.0
    metrics_mock.debt_to_equity = 1.8
    metrics_mock.current_ratio = 1.0
    metrics_mock.free_cash_flow = 110e9
    metrics_mock.revenue_growth = 0.08
    metrics_mock.earnings_growth = 0.10
    metrics_mock.capex_to_revenue = 3.0
    service.get_key_metrics.return_value = metrics_mock
    
    return service


@pytest.fixture
def mock_llm_client():
    client = MagicMock()
    client.chat = AsyncMock(
        return_value=MagicMock(content="AI 分析报告内容...")
    )
    return client


@pytest.fixture
def analysis_service(mock_data_service, mock_llm_client):
    return AnalysisService(
        data_service=mock_data_service,
        llm_client=mock_llm_client,
        prompt_engine=MagicMock(assemble=MagicMock(return_value="system prompt")),
    )


@pytest.mark.asyncio
async def test_analyze_company(analysis_service):
    request = AnalysisRequest(ticker="AAPL")
    report = await analysis_service.analyze(request)
    assert report["ticker"] == "AAPL"
    assert "scores" in report
    assert "ai_analysis" in report
