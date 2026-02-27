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
            # yfinance doesn't have a good search API, so we just return the query as ticker
            # In a real app, we might use a separate search API or database
            # But yfinance.Tickers might work for multiple tickers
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
