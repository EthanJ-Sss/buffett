import logging
from dataclasses import dataclass
from datetime import datetime
import json
import requests

import yfinance as yf
import pandas as pd

logger = logging.getLogger(__name__)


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
    shares_outstanding: float | None = None
    forward_pe: float | None = None
    is_mock: bool = False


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
    net_income: float | None = None
    depreciation: float | None = None
    capex: float | None = None
    working_capital_change: float | None = None
    is_mock: bool = False


class DataService:
    def normalize_ticker(self, ticker: str) -> str:
        return ticker.strip().upper()

    def quote_from_upload(self, data) -> CompanyQuote:
        """Build CompanyQuote from UploadedFinancialData (no yfinance)."""
        return CompanyQuote(
            ticker=data.ticker.upper(),
            name=data.company_name,
            price=data.price,
            market_cap=data.market_cap,
            pe_ratio=data.pe_ratio,
            pb_ratio=data.pb_ratio,
            dividend_yield=data.dividend_yield,
            sector=data.sector or "",
            industry=data.industry or "",
            currency=data.currency or "USD",
            exchange="USER_UPLOAD",
            shares_outstanding=data.shares_outstanding,
            forward_pe=data.forward_pe,
            is_mock=False,
        )

    def metrics_from_upload(self, data) -> FinancialMetrics:
        """Build FinancialMetrics from UploadedFinancialData (no yfinance)."""
        capex_abs = abs(data.capex) if data.capex is not None else None
        capex_to_rev = None
        if capex_abs is not None and data.market_cap and data.price:
            rev_est = data.market_cap * (data.net_margin / 100) / (data.net_margin / 100) if data.net_margin else None
            if rev_est and rev_est > 0:
                capex_to_rev = (capex_abs / rev_est) * 100
        return FinancialMetrics(
            ticker=data.ticker.upper(),
            roe=data.roe,
            roa=data.roa,
            net_margin=data.net_margin,
            gross_margin=data.gross_margin,
            debt_to_equity=data.debt_to_equity,
            current_ratio=data.current_ratio,
            free_cash_flow=data.free_cash_flow,
            revenue_growth=data.revenue_growth,
            earnings_growth=data.earnings_growth,
            capex_to_revenue=capex_to_rev,
            net_income=data.net_income,
            depreciation=data.depreciation,
            capex=capex_abs,
            working_capital_change=data.working_capital_change,
            is_mock=False,
        )

    def get_quote(self, ticker: str) -> CompanyQuote:
        """Get real-time quote for a company."""
        ticker = self.normalize_ticker(ticker)
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
        except (json.JSONDecodeError, requests.exceptions.RequestException, Exception) as e:
            logger.error("Error fetching quote for %s: %s", ticker, e)
            print(f"[DataService] get_quote FAILED for {ticker}: {e} → using mock", flush=True)
            return CompanyQuote(
                ticker=ticker,
                name=f"{ticker} (模拟数据)",
                price=150.0,
                market_cap=2000000000000,
                pe_ratio=25.0,
                pb_ratio=5.0,
                dividend_yield=0.005,
                sector="Technology",
                industry="Consumer Electronics",
                currency="USD",
                exchange="NASDAQ",
                is_mock=True,
            )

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
            shares_outstanding=info.get("sharesOutstanding"),
            forward_pe=info.get("forwardPE"),
        )

    def get_financials(self, ticker: str) -> dict:
        """Get financial statements (income, balance sheet, cash flow)."""
        ticker = self.normalize_ticker(ticker)
        try:
            stock = yf.Ticker(ticker)
            return {
                "income_statement": self._df_to_dict(stock.income_stmt),
                "balance_sheet": self._df_to_dict(stock.balance_sheet),
                "cash_flow": self._df_to_dict(stock.cashflow),
            }
        except Exception as e:
            logger.error("Error fetching financials for %s: %s", ticker, e)
            return {
                "income_statement": {},
                "balance_sheet": {},
                "cash_flow": {},
            }

    def get_key_metrics(self, ticker: str) -> FinancialMetrics:
        """Calculate key financial metrics for Buffett-Munger analysis."""
        ticker = self.normalize_ticker(ticker)
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            income = stock.income_stmt
            balance = stock.balance_sheet
            cashflow = stock.cashflow

            if (income is None or income.empty) and (balance is None or balance.empty):
                raise ValueError("Empty financial data")

            net_income = self._get_latest(income, "Net Income")
            total_revenue = self._get_latest(income, "Total Revenue")
            gross_profit = self._get_latest(income, "Gross Profit")
            total_assets = self._get_latest(balance, "Total Assets")
            shareholders_equity = self._get_latest(balance, "Stockholders Equity")
            total_debt = self._get_latest(balance, "Total Debt")
            current_assets = self._get_latest(balance, "Current Assets")
            current_liabilities = self._get_latest(balance, "Current Liabilities")
            operating_cf = self._get_latest(cashflow, "Operating Cash Flow")
            capex_raw = self._get_latest(cashflow, "Capital Expenditure")
            capex_abs = abs(capex_raw) if capex_raw is not None else 0
            depreciation = self._get_latest(cashflow, "Depreciation And Amortization")
            wc_change = self._get_latest(cashflow, "Change In Working Capital")

            fcf = (operating_cf - capex_abs) if operating_cf is not None else None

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
                capex_to_revenue=self._safe_divide(capex_abs, total_revenue, multiply=100),
                net_income=net_income,
                depreciation=depreciation,
                capex=capex_abs,
                working_capital_change=wc_change,
            )
        except Exception as e:
            logger.exception("Error fetching metrics for %s", ticker)
            print(f"[DataService] get_key_metrics FAILED for {ticker}: {e} → using mock", flush=True)
            return FinancialMetrics(
                ticker=ticker,
                roe=25.0,
                roa=15.0,
                net_margin=20.0,
                gross_margin=40.0,
                debt_to_equity=0.5,
                current_ratio=1.5,
                free_cash_flow=50000000000,
                revenue_growth=0.1,
                earnings_growth=0.12,
                capex_to_revenue=5.0,
                is_mock=True,
            )

    def get_history(self, ticker: str, period: str = "10y") -> list[dict]:
        """Get historical price data."""
        ticker = self.normalize_ticker(ticker)
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)

            if hist.empty:
                raise ValueError("Empty history")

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
        except Exception as e:
            logger.error("Error fetching history for %s: %s", ticker, e)
            current_year = datetime.now().year
            return [
                {
                    "date": f"{current_year - 9 + i}-12-31",
                    "open": 100.0 * (1.1 ** i),
                    "high": 100.0 * (1.1 ** i) * 1.05,
                    "low": 100.0 * (1.1 ** i) * 0.95,
                    "close": 100.0 * (1.1 ** i),
                    "volume": 1000000,
                }
                for i in range(10)
            ]

    def get_historical_metrics(self, ticker: str) -> tuple[list[dict], bool]:
        """Get yearly historical financial metrics for trend analysis.

        Returns (data, is_mock) tuple. ``data`` is sorted by year ascending
        with revenue, netIncome, roe, debtToEquity, netMargin, grossMargin,
        and freeCashFlow.
        """
        ticker = self.normalize_ticker(ticker)
        try:
            stock = yf.Ticker(ticker)
            income = stock.income_stmt
            balance = stock.balance_sheet
            cashflow = stock.cashflow

            if income is None or income.empty:
                raise ValueError("Empty income statement")

            results = []
            for col in income.columns:
                year = col.strftime("%Y") if hasattr(col, "strftime") else str(col)[:4]

                net_income = self._cell(income, "Net Income", col)
                total_revenue = self._cell(income, "Total Revenue", col)
                gross_profit = self._cell(income, "Gross Profit", col)

                equity = self._cell(balance, "Stockholders Equity", col)
                total_debt = self._cell(balance, "Total Debt", col)

                operating_cf = self._cell(cashflow, "Operating Cash Flow", col)
                capex_val = self._cell(cashflow, "Capital Expenditure", col)

                fcf = None
                if operating_cf is not None and capex_val is not None:
                    fcf = operating_cf - abs(capex_val)

                roe = self._safe_divide(net_income, equity, multiply=100)
                d_e = self._safe_divide(total_debt, equity)
                gm = self._safe_divide(gross_profit, total_revenue, multiply=100)
                nm = self._safe_divide(net_income, total_revenue, multiply=100)

                results.append({
                    "year": year,
                    "revenue": total_revenue,
                    "netIncome": net_income,
                    "roe": round(roe, 2) if roe is not None else None,
                    "debtToEquity": round(d_e, 2) if d_e is not None else None,
                    "grossMargin": round(gm, 2) if gm is not None else None,
                    "netMargin": round(nm, 2) if nm is not None else None,
                    "freeCashFlow": fcf,
                })

            results.sort(key=lambda x: x["year"])
            return results, False
        except Exception as e:
            logger.error("Error fetching historical metrics for %s: %s", ticker, e)
            print(f"[DataService] get_historical_metrics FAILED for {ticker}: {e} → using mock", flush=True)
            return self._mock_historical_metrics(), True

    def _mock_historical_metrics(self) -> list[dict]:
        current_year = datetime.now().year
        base_rev = 260_000_000_000
        base_ni = 57_000_000_000
        mock = []
        for i in range(5):
            year = current_year - 5 + i
            growth = 1.0 + 0.06 * i
            rev = base_rev * growth
            ni = base_ni * growth
            mock.append({
                "year": str(year),
                "revenue": round(rev),
                "netIncome": round(ni),
                "roe": round(120 + i * 5, 2),
                "debtToEquity": round(1.8 - i * 0.1, 2),
                "grossMargin": round(42.0 + i * 0.5, 2),
                "netMargin": round(21.0 + i * 0.3, 2),
                "freeCashFlow": round(ni * 0.9),
            })
        return mock

    def _cell(self, df: pd.DataFrame, field: str, col) -> float | None:
        """Safely get a single cell value from a DataFrame."""
        if df is None or df.empty or field not in df.index:
            return None
        try:
            val = df.loc[field, col]
            if pd.notna(val):
                return float(val)
        except (KeyError, TypeError):
            pass
        return None

    def search_company(self, query: str) -> list[dict]:
        """Search for companies by name or ticker."""
        try:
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
