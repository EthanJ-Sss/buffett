# Phase 16: 公司分析量化评分引擎

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现设计文档中的四维量化评估框架（业务质量、财务健康、管理层、估值），基于 `investment-criteria.json` 对公司进行评分。

**预估时间:** 1天

**依赖:** Phase 5（投资评估框架）, Phase 15（财务数据服务）

---

## 交付物

- [x] Scorer 引擎完成（四维评分）
- [x] 业务质量评分器完成
- [x] 财务健康评分器完成
- [x] 管理层评分器完成（基于 AI + 手动输入）
- [x] 估值评分器完成
- [x] 综合评分和加权计算完成
- [x] 单元测试全部通过

---

## Task 1: 评分数据模型

**Files:**
- Create: `backend/app/models/analysis.py`

**Step 1: 定义分析模型**

```python
# backend/app/models/analysis.py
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
```

---

## Task 2: 四维评分器

**Files:**
- Create: `backend/app/core/analysis/scorer.py`
- Test: `backend/tests/core/analysis/test_scorer.py`

**Step 1: 编写测试**

```python
# backend/tests/core/analysis/test_scorer.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现评分器**

```python
# backend/app/core/analysis/scorer.py
from app.models.analysis import (
    CriterionResult,
    DimensionResult,
    OverallScore,
    ScoreLevel,
)
from app.services.data_service import CompanyQuote, FinancialMetrics


def _level_from_score(score: float) -> ScoreLevel:
    if score >= 80:
        return ScoreLevel.EXCELLENT
    if score >= 60:
        return ScoreLevel.GOOD
    if score >= 40:
        return ScoreLevel.AVERAGE
    if score >= 20:
        return ScoreLevel.POOR
    return ScoreLevel.TERRIBLE


class CompanyScorer:
    WEIGHTS = {
        "business_quality": 0.30,
        "financial_health": 0.25,
        "management_quality": 0.20,
        "valuation": 0.25,
    }

    def score_business_quality(
        self, quote: CompanyQuote, metrics: FinancialMetrics
    ) -> DimensionResult:
        criteria = []

        # ROE consistency
        roe_score = min(100, (metrics.roe / 15) * 100) if metrics.roe else 0
        criteria.append(CriterionResult(
            name="consistent_roe", label="ROE",
            score=min(100, roe_score), value=metrics.roe, threshold=15.0,
            explanation=f"ROE: {metrics.roe:.1f}%" if metrics.roe else "数据不可用",
        ))

        # Profit margins
        margin_score = min(100, (metrics.net_margin / 20) * 100) if metrics.net_margin else 0
        criteria.append(CriterionResult(
            name="profit_margins", label="净利润率",
            score=min(100, margin_score), value=metrics.net_margin, threshold=20.0,
            explanation=f"净利润率: {metrics.net_margin:.1f}%" if metrics.net_margin else "数据不可用",
        ))

        # Revenue growth
        growth_score = min(100, (metrics.revenue_growth * 100 / 10) * 100) if metrics.revenue_growth else 50
        criteria.append(CriterionResult(
            name="revenue_growth", label="收入增长",
            score=min(100, max(0, growth_score)), value=metrics.revenue_growth,
            explanation=f"收入增长: {metrics.revenue_growth*100:.1f}%" if metrics.revenue_growth else "数据不可用",
        ))

        avg_score = sum(c.score for c in criteria) / len(criteria) if criteria else 0

        return DimensionResult(
            dimension="business_quality", label="业务质量",
            weight=self.WEIGHTS["business_quality"],
            score=avg_score, level=_level_from_score(avg_score),
            criteria=criteria,
        )

    def score_financial_health(self, metrics: FinancialMetrics) -> DimensionResult:
        criteria = []

        # Debt to equity
        if metrics.debt_to_equity is not None:
            de_score = max(0, 100 - (metrics.debt_to_equity / 0.5) * 50)
        else:
            de_score = 50
        criteria.append(CriterionResult(
            name="debt_to_equity", label="负债/权益比",
            score=min(100, max(0, de_score)), value=metrics.debt_to_equity, threshold=0.5,
            explanation=f"负债/权益: {metrics.debt_to_equity:.2f}" if metrics.debt_to_equity else "数据不可用",
        ))

        # Current ratio
        if metrics.current_ratio is not None:
            cr_score = min(100, (metrics.current_ratio / 1.5) * 100)
        else:
            cr_score = 50
        criteria.append(CriterionResult(
            name="current_ratio", label="流动比率",
            score=min(100, max(0, cr_score)), value=metrics.current_ratio, threshold=1.5,
            explanation=f"流动比率: {metrics.current_ratio:.2f}" if metrics.current_ratio else "数据不可用",
        ))

        # Free cash flow
        fcf_score = 80 if metrics.free_cash_flow and metrics.free_cash_flow > 0 else 20
        criteria.append(CriterionResult(
            name="free_cash_flow", label="自由现金流",
            score=fcf_score, value=metrics.free_cash_flow,
            explanation="自由现金流为正" if fcf_score > 50 else "自由现金流为负或不可用",
        ))

        # Capex ratio
        if metrics.capex_to_revenue is not None:
            capex_score = max(0, 100 - (metrics.capex_to_revenue / 50) * 100)
        else:
            capex_score = 50
        criteria.append(CriterionResult(
            name="capex_ratio", label="资本支出/收入",
            score=min(100, max(0, capex_score)), value=metrics.capex_to_revenue, threshold=50.0,
            explanation=f"资本支出占收入: {metrics.capex_to_revenue:.1f}%" if metrics.capex_to_revenue else "数据不可用",
        ))

        avg_score = sum(c.score for c in criteria) / len(criteria) if criteria else 0

        return DimensionResult(
            dimension="financial_health", label="财务健康",
            weight=self.WEIGHTS["financial_health"],
            score=avg_score, level=_level_from_score(avg_score),
            criteria=criteria,
        )

    def score_management_quality(
        self, manual_data: dict | None = None
    ) -> DimensionResult:
        """Management quality — partially based on manual/AI input."""
        base_score = 50
        criteria = []

        if manual_data:
            for key in ["capital_allocation", "shareholder_friendly", "insider_ownership", "candor"]:
                value = manual_data.get(key, 50)
                criteria.append(CriterionResult(
                    name=key, label=key.replace("_", " ").title(),
                    score=float(value),
                    explanation=f"手动输入评分: {value}",
                ))
            base_score = sum(c.score for c in criteria) / len(criteria)
        else:
            criteria.append(CriterionResult(
                name="default", label="默认评分",
                score=50,
                explanation="未提供管理层数据，使用默认评分。建议手动补充。",
            ))

        return DimensionResult(
            dimension="management_quality", label="管理层质量",
            weight=self.WEIGHTS["management_quality"],
            score=base_score, level=_level_from_score(base_score),
            criteria=criteria,
        )

    def score_valuation(
        self, quote: CompanyQuote, metrics: FinancialMetrics
    ) -> DimensionResult:
        criteria = []

        # PE ratio
        if quote.pe_ratio is not None:
            pe_score = max(0, 100 - (quote.pe_ratio / 30) * 50)
        else:
            pe_score = 50
        criteria.append(CriterionResult(
            name="pe_ratio", label="市盈率 (PE)",
            score=min(100, max(0, pe_score)), value=quote.pe_ratio,
            explanation=f"PE: {quote.pe_ratio:.1f}" if quote.pe_ratio else "数据不可用",
        ))

        # PB ratio
        if quote.pb_ratio is not None:
            pb_score = max(0, 100 - (quote.pb_ratio / 5) * 50)
        else:
            pb_score = 50
        criteria.append(CriterionResult(
            name="pb_ratio", label="市净率 (PB)",
            score=min(100, max(0, pb_score)), value=quote.pb_ratio,
            explanation=f"PB: {quote.pb_ratio:.1f}" if quote.pb_ratio else "数据不可用",
        ))

        # Owner earnings yield (simplified: 1/PE)
        if quote.pe_ratio and quote.pe_ratio > 0:
            earnings_yield = (1 / quote.pe_ratio) * 100
            ey_score = min(100, earnings_yield * 10)
        else:
            ey_score = 50
            earnings_yield = None
        criteria.append(CriterionResult(
            name="owner_earnings_yield", label="股东盈余收益率",
            score=min(100, max(0, ey_score)), value=earnings_yield,
            explanation=f"盈余收益率: {earnings_yield:.1f}%" if earnings_yield else "数据不可用",
        ))

        avg_score = sum(c.score for c in criteria) / len(criteria) if criteria else 0

        return DimensionResult(
            dimension="valuation", label="估值水平",
            weight=self.WEIGHTS["valuation"],
            score=avg_score, level=_level_from_score(avg_score),
            criteria=criteria,
        )

    def score_overall(
        self,
        quote: CompanyQuote,
        metrics: FinancialMetrics,
        manual_data: dict | None = None,
    ) -> OverallScore:
        dimensions = [
            self.score_business_quality(quote, metrics),
            self.score_financial_health(metrics),
            self.score_management_quality(manual_data),
            self.score_valuation(quote, metrics),
        ]

        weighted_score = sum(d.score * d.weight for d in dimensions)

        strengths = [
            f"{d.label}: {d.score:.0f}/100"
            for d in dimensions if d.score >= 70
        ]
        weaknesses = [
            f"{d.label}: {d.score:.0f}/100"
            for d in dimensions if d.score < 50
        ]

        return OverallScore(
            ticker=quote.ticker,
            company_name=quote.name,
            overall_score=weighted_score,
            overall_level=_level_from_score(weighted_score),
            dimensions=dimensions,
            strengths=strengths,
            weaknesses=weaknesses,
        )
```

**Step 4: 运行测试**

```bash
pytest tests/core/analysis/test_scorer.py -v
# Expected: 3 passed
```

---

## Task 3: 红旗检查器

**Files:**
- Create: `backend/app/core/analysis/risk_checker.py`
- Test: `backend/tests/core/analysis/test_risk_checker.py`

**Step 1: 编写测试**

```python
# backend/tests/core/analysis/test_risk_checker.py
import pytest
from app.core.analysis.risk_checker import RiskChecker
from app.services.data_service import FinancialMetrics


def test_check_excessive_debt():
    checker = RiskChecker()
    metrics = FinancialMetrics(
        ticker="TEST", roe=10.0, roa=5.0, net_margin=10.0,
        gross_margin=30.0, debt_to_equity=2.0, current_ratio=0.8,
        free_cash_flow=-100, revenue_growth=-0.05,
        earnings_growth=-0.1, capex_to_revenue=60.0,
    )
    risks = checker.check_all(metrics)
    triggered = [r for r in risks if r.triggered]
    assert len(triggered) >= 2  # excessive debt + negative FCF at minimum
```

**Step 2: 实现红旗检查器**

基于 `red-flags.json` 中定义的规则，检查每个红旗条件。

---

## Task 4: 提交

```bash
git add .
git commit -m "feat: phase 16 - four-dimensional scoring engine with risk checker"
```

---

## Review 检查清单

- [ ] 四个维度权重之和为 1.0（0.30 + 0.25 + 0.20 + 0.25）
- [ ] 各指标评分在 0-100 范围内
- [ ] 空数据/异常数据不会导致崩溃
- [ ] 管理层评分支持手动输入
- [ ] 红旗检查器覆盖所有定义的风险因素
- [ ] 综合评分正确加权计算
- [ ] 所有测试通过
