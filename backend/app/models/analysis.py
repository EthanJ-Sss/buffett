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
