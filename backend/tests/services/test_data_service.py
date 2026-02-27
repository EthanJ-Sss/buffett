import pytest
from unittest.mock import MagicMock, patch

from app.services.data_service import DataService, CompanyQuote, FinancialMetrics


@pytest.fixture
def data_service():
    return DataService()


def test_parse_ticker():
    service = DataService()
    assert service.normalize_ticker("AAPL") == "AAPL"
    assert service.normalize_ticker("aapl") == "AAPL"


def test_calculate_roe():
    service = DataService()
    roe = service._calculate_roe(net_income=1000, equity=5000)
    assert roe == pytest.approx(20.0)


def test_calculate_roe_zero_equity():
    service = DataService()
    roe = service._calculate_roe(net_income=1000, equity=0)
    assert roe is None


def test_calculate_debt_to_equity():
    service = DataService()
    ratio = service._calculate_debt_to_equity(debt=2000, equity=5000)
    assert ratio == pytest.approx(0.4)
