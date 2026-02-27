from dataclasses import dataclass, field
from enum import Enum

from pydantic import BaseModel


class ScoreLevel(str, Enum):
    EXCELLENT = "excellent"    # 80-100
    GOOD = "good"              # 60-79
    AVERAGE = "average"        # 40-59
    POOR = "poor"              # 20-39
    TERRIBLE = "terrible"      # 0-19


class CriterionResult(BaseModel):
    name: str
    label: str
    score: float  # 0-100
    value: float | str | None = None
    threshold: float | None = None
    explanation: str = ""


class DimensionResult(BaseModel):
    dimension: str
    label: str
    weight: float
    score: float  # 0-100
    level: ScoreLevel
    criteria: list[CriterionResult] = []


class OverallScore(BaseModel):
    ticker: str
    company_name: str
    overall_score: float  # 0-100
    overall_level: ScoreLevel
    dimensions: list[DimensionResult]
    strengths: list[str] = []
    weaknesses: list[str] = []


class AnalysisRequest(BaseModel):
    ticker: str
    manual_data: dict | None = None


class MoatAnalysis(BaseModel):
    moat_type: str
    moat_label: str
    moat_width: str  # "wide", "narrow", "none"
    moat_trend: str  # "widening", "stable", "narrowing"
    explanation: str


class RiskFactor(BaseModel):
    id: str
    label: str
    severity: str  # "critical", "high", "medium", "low"
    description: str
    triggered: bool


class DCFInput(BaseModel):
    free_cash_flow: float
    growth_rate: float = 0.08  # 高速增长期增长率
    terminal_growth_rate: float = 0.03  # 永续增长率
    discount_rate: float = 0.10  # 折现率 (WACC)
    high_growth_years: int = 10
    shares_outstanding: float = 1


class ValuationResult(BaseModel):
    method: str
    label: str
    intrinsic_value_per_share: float | None
    current_price: float
    margin_of_safety: float | None  # percentage
    verdict: str  # "undervalued", "fairly_valued", "overvalued", "n/a"
    details: dict = {}


class ValuationSummary(BaseModel):
    ticker: str
    company_name: str
    current_price: float
    valuations: list[ValuationResult]
    average_intrinsic_value: float | None
    average_margin_of_safety: float | None
    overall_verdict: str
