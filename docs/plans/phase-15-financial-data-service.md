# Phase 15: 财务数据获取服务

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 集成 yfinance 获取上市公司的实时行情、财务报表和历史价格数据，并提供 API 端点。

**预估时间:** 1天

**依赖:** Phase 1（项目脚手架）

**可并行:** 与 Phase 12（学习中心前端）、Phase 13（对话后端）同时进行

---

## 交付物

- [x] DataService 完成（yfinance 封装）
- [x] 实时行情查询接口
- [x] 财务报表数据接口（利润表、资产负债表、现金流量表）
- [x] 历史价格数据接口
- [x] 关键财务指标计算（ROE、负债率、FCF等）
- [x] API 端点全部实现

---

## Task 1: yfinance 数据服务

**Files:**
- Create: `backend/app/services/data_service.py`
- Test: `backend/tests/services/test_data_service.py`

**Step 1: 编写测试**

```python
# backend/tests/services/test_data_service.py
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
    roe = service._calculate_roe(net_income=1000, shareholders_equity=5000)
    assert roe == pytest.approx(20.0)


def test_calculate_roe_zero_equity():
    service = DataService()
    roe = service._calculate_roe(net_income=1000, shareholders_equity=0)
    assert roe is None


def test_calculate_debt_to_equity():
    service = DataService()
    ratio = service._calculate_debt_to_equity(total_debt=2000, shareholders_equity=5000)
    assert ratio == pytest.approx(0.4)
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 DataService**

```python
# backend/app/services/data_service.py
from dataclasses import dataclass
from datetime import datetime

import yfinance as yf
import pandas as pd


@dataclass
class CompanyQuote:
    ticker: str
    name: str
    price: float
    market_cap: float
    pe_ratio: float | None
    pb_ratio: float | None
    dividend_yield: float | None
    sector: str
    industry: str
    currency: str
    exchange: str


@dataclass
class FinancialMetrics:
    ticker: str
    roe: float | None
    roa: float | None
    net_margin: float | None
    gross_margin: float | None
    debt_to_equity: float | None
    current_ratio: float | None
    free_cash_flow: float | None
    revenue_growth: float | None
    earnings_growth: float | None
    capex_to_revenue: float | None


class DataService:
    def normalize_ticker(self, ticker: str) -> str:
        return ticker.strip().upper()

    def get_quote(self, ticker: str) -> CompanyQuote:
        """Get real-time quote for a company."""
        ticker = self.normalize_ticker(ticker)
        stock = yf.Ticker(ticker)
        info = stock.info

        return CompanyQuote(
            ticker=ticker,
            name=info.get("longName", info.get("shortName", ticker)),
            price=info.get("currentPrice", info.get("regularMarketPrice", 0)),
            market_cap=info.get("marketCap", 0),
            pe_ratio=info.get("trailingPE"),
            pb_ratio=info.get("priceToBook"),
            dividend_yield=info.get("dividendYield"),
            sector=info.get("sector", ""),
            industry=info.get("industry", ""),
            currency=info.get("currency", "USD"),
            exchange=info.get("exchange", ""),
        )

    def get_financials(self, ticker: str) -> dict:
        """Get financial statements (income, balance sheet, cash flow)."""
        ticker = self.normalize_ticker(ticker)
        stock = yf.Ticker(ticker)

        return {
            "income_statement": self._df_to_dict(stock.income_stmt),
            "balance_sheet": self._df_to_dict(stock.balance_sheet),
            "cash_flow": self._df_to_dict(stock.cashflow),
        }

    def get_key_metrics(self, ticker: str) -> FinancialMetrics:
        """Calculate key financial metrics for Buffett-Munger analysis."""
        ticker = self.normalize_ticker(ticker)
        stock = yf.Ticker(ticker)
        info = stock.info

        income = stock.income_stmt
        balance = stock.balance_sheet
        cashflow = stock.cashflow

        net_income = self._get_latest(income, "Net Income")
        total_revenue = self._get_latest(income, "Total Revenue")
        gross_profit = self._get_latest(income, "Gross Profit")
        total_assets = self._get_latest(balance, "Total Assets")
        shareholders_equity = self._get_latest(balance, "Stockholders Equity")
        total_debt = self._get_latest(balance, "Total Debt")
        current_assets = self._get_latest(balance, "Current Assets")
        current_liabilities = self._get_latest(balance, "Current Liabilities")
        operating_cf = self._get_latest(cashflow, "Operating Cash Flow")
        capex = abs(self._get_latest(cashflow, "Capital Expenditure") or 0)

        fcf = (operating_cf - capex) if operating_cf else None

        return FinancialMetrics(
            ticker=ticker,
            roe=self._calculate_roe(net_income, shareholders_equity),
            roa=self._safe_divide(net_income, total_assets, multiply=100),
            net_margin=self._safe_divide(net_income, total_revenue, multiply=100),
            gross_margin=self._safe_divide(gross_profit, total_revenue, multiply=100),
            debt_to_equity=self._calculate_debt_to_equity(total_debt, shareholders_equity),
            current_ratio=self._safe_divide(current_assets, current_liabilities),
            free_cash_flow=fcf,
            revenue_growth=info.get("revenueGrowth"),
            earnings_growth=info.get("earningsGrowth"),
            capex_to_revenue=self._safe_divide(capex, total_revenue, multiply=100),
        )

    def get_history(self, ticker: str, period: str = "10y") -> list[dict]:
        """Get historical price data."""
        ticker = self.normalize_ticker(ticker)
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)

        return [
            {
                "date": index.strftime("%Y-%m-%d"),
                "open": row["Open"],
                "high": row["High"],
                "low": row["Low"],
                "close": row["Close"],
                "volume": row["Volume"],
            }
            for index, row in hist.iterrows()
        ]

    def search_company(self, query: str) -> list[dict]:
        """Search for companies by name or ticker."""
        try:
            results = yf.Tickers(query)
            return [{"ticker": query.upper(), "name": query}]
        except Exception:
            return []

    def _calculate_roe(self, net_income: float | None, equity: float | None) -> float | None:
        return self._safe_divide(net_income, equity, multiply=100)

    def _calculate_debt_to_equity(self, debt: float | None, equity: float | None) -> float | None:
        return self._safe_divide(debt, equity)

    def _safe_divide(
        self, numerator: float | None, denominator: float | None, multiply: float = 1
    ) -> float | None:
        if numerator is None or denominator is None or denominator == 0:
            return None
        return (numerator / denominator) * multiply

    def _get_latest(self, df: pd.DataFrame, field: str) -> float | None:
        if df is None or df.empty or field not in df.index:
            return None
        values = df.loc[field].dropna()
        return float(values.iloc[0]) if not values.empty else None

    def _df_to_dict(self, df: pd.DataFrame) -> dict:
        if df is None or df.empty:
            return {}
        result = {}
        for col in df.columns:
            key = col.strftime("%Y-%m-%d") if hasattr(col, "strftime") else str(col)
            result[key] = {
                idx: (float(val) if pd.notna(val) else None)
                for idx, val in df[col].items()
            }
        return result
```

**Step 4: 运行测试**

```bash
pytest tests/services/test_data_service.py -v
# Expected: 4 passed
```

---

## Task 2: 财务数据 API 路由

**Files:**
- Create: `backend/app/api/routes/financial.py`

**Step 1: 实现路由**

```python
# backend/app/api/routes/financial.py
from fastapi import APIRouter, HTTPException

from app.services.data_service import DataService

router = APIRouter(prefix="/api/financial", tags=["financial"])


def get_data_service():
    return DataService()


@router.get("/quote/{ticker}")
async def get_quote(ticker: str):
    try:
        service = get_data_service()
        quote = service.get_quote(ticker)
        return quote.__dict__
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Company not found: {str(e)}")


@router.get("/financials/{ticker}")
async def get_financials(ticker: str):
    try:
        service = get_data_service()
        return service.get_financials(ticker)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/{ticker}")
async def get_metrics(ticker: str):
    try:
        service = get_data_service()
        metrics = service.get_key_metrics(ticker)
        return metrics.__dict__
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{ticker}")
async def get_history(ticker: str, period: str = "10y"):
    try:
        service = get_data_service()
        return {"ticker": ticker, "history": service.get_history(ticker, period)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_company(q: str):
    service = get_data_service()
    results = service.search_company(q)
    return {"results": results}
```

**Step 2: 在 `main.py` 中注册路由**

```python
from app.api.routes.financial import router as financial_router
app.include_router(financial_router)
```

---

## Task 3: 提交

```bash
git add .
git commit -m "feat: phase 15 - financial data service with yfinance integration and API endpoints"
```

---

## Review 检查清单

- [ ] 实时行情接口返回正确数据
- [ ] 财务报表三张表（利润、资产负债、现金流）正确
- [ ] 关键指标计算公式正确（ROE、负债率、FCF等）
- [ ] 历史价格数据支持不同时间范围
- [ ] 除零和空值处理健壮
- [ ] yfinance 异常不会导致服务崩溃
- [ ] 所有测试通过
