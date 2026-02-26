# Phase 17: 内在价值计算与估值模型

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现 DCF 现金流折现模型、股东盈余估值法和相对估值法，计算公司内在价值和安全边际。

**预估时间:** 1天

**依赖:** Phase 15（财务数据服务）, Phase 16（评分引擎）

---

## 交付物

- [x] DCF 现金流折现模型完成
- [x] 股东盈余 (Owner Earnings) 估值法完成
- [x] PE/PB 相对估值完成
- [x] 安全边际计算完成
- [x] 估值结果汇总（多种方法对比）
- [x] 单元测试全部通过

---

## Task 1: 估值数据模型

**Files:**
- Modify: `backend/app/models/analysis.py`

**Step 1: 添加估值相关模型**

```python
# 在 analysis.py 中添加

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
    verdict: str  # "undervalued", "fairly_valued", "overvalued"
    details: dict = {}


class ValuationSummary(BaseModel):
    ticker: str
    company_name: str
    current_price: float
    valuations: list[ValuationResult]
    average_intrinsic_value: float | None
    average_margin_of_safety: float | None
    overall_verdict: str
```

---

## Task 2: DCF 模型

**Files:**
- Create: `backend/app/core/analysis/valuation.py`
- Test: `backend/tests/core/analysis/test_valuation.py`

**Step 1: 编写测试**

```python
# backend/tests/core/analysis/test_valuation.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现估值引擎**

```python
# backend/app/core/analysis/valuation.py
from app.models.analysis import DCFInput, ValuationResult, ValuationSummary


class ValuationEngine:
    def dcf_valuation(
        self, inputs: DCFInput, current_price: float
    ) -> ValuationResult:
        """Discounted Cash Flow model — two-stage growth."""
        if inputs.free_cash_flow <= 0:
            return ValuationResult(
                method="dcf", label="DCF 现金流折现",
                intrinsic_value_per_share=0, current_price=current_price,
                margin_of_safety=None, verdict="n/a",
                details={"reason": "自由现金流为零或负数，DCF不适用"},
            )

        # Stage 1: High growth period
        pv_stage1 = 0.0
        fcf = inputs.free_cash_flow
        for year in range(1, inputs.high_growth_years + 1):
            fcf *= (1 + inputs.growth_rate)
            pv_stage1 += fcf / ((1 + inputs.discount_rate) ** year)

        # Stage 2: Terminal value (Gordon Growth Model)
        terminal_fcf = fcf * (1 + inputs.terminal_growth_rate)
        terminal_value = terminal_fcf / (inputs.discount_rate - inputs.terminal_growth_rate)
        pv_terminal = terminal_value / (
            (1 + inputs.discount_rate) ** inputs.high_growth_years
        )

        total_value = pv_stage1 + pv_terminal
        per_share = total_value / inputs.shares_outstanding

        mos = self.calculate_margin_of_safety(per_share, current_price)
        verdict = self._verdict_from_mos(mos)

        return ValuationResult(
            method="dcf", label="DCF 现金流折现",
            intrinsic_value_per_share=round(per_share, 2),
            current_price=current_price,
            margin_of_safety=round(mos, 1),
            verdict=verdict,
            details={
                "pv_stage1": round(pv_stage1, 0),
                "pv_terminal": round(pv_terminal, 0),
                "total_enterprise_value": round(total_value, 0),
                "growth_rate": inputs.growth_rate,
                "discount_rate": inputs.discount_rate,
                "terminal_growth_rate": inputs.terminal_growth_rate,
            },
        )

    def owner_earnings_valuation(
        self,
        net_income: float,
        depreciation: float,
        capex: float,
        working_capital_change: float,
        shares_outstanding: float,
        current_price: float,
        required_return: float = 0.10,
    ) -> ValuationResult:
        """Buffett's Owner Earnings method."""
        owner_earnings = net_income + depreciation - capex - working_capital_change

        if owner_earnings <= 0:
            return ValuationResult(
                method="owner_earnings", label="股东盈余法",
                intrinsic_value_per_share=0, current_price=current_price,
                margin_of_safety=None, verdict="n/a",
                details={"reason": "股东盈余为负"},
            )

        intrinsic_value = owner_earnings / required_return
        per_share = intrinsic_value / shares_outstanding

        mos = self.calculate_margin_of_safety(per_share, current_price)

        return ValuationResult(
            method="owner_earnings", label="股东盈余法",
            intrinsic_value_per_share=round(per_share, 2),
            current_price=current_price,
            margin_of_safety=round(mos, 1),
            verdict=self._verdict_from_mos(mos),
            details={
                "owner_earnings": round(owner_earnings, 0),
                "required_return": required_return,
            },
        )

    def pe_relative_valuation(
        self,
        current_pe: float,
        historical_avg_pe: float,
        industry_avg_pe: float,
        current_price: float,
        eps: float,
    ) -> ValuationResult:
        """PE-based relative valuation."""
        fair_pe = (historical_avg_pe + industry_avg_pe) / 2
        fair_value = fair_pe * eps

        mos = self.calculate_margin_of_safety(fair_value, current_price)

        return ValuationResult(
            method="pe_relative", label="PE 相对估值",
            intrinsic_value_per_share=round(fair_value, 2),
            current_price=current_price,
            margin_of_safety=round(mos, 1),
            verdict=self._verdict_from_mos(mos),
            details={
                "current_pe": current_pe,
                "historical_avg_pe": historical_avg_pe,
                "industry_avg_pe": industry_avg_pe,
                "fair_pe": fair_pe,
                "eps": eps,
            },
        )

    def calculate_margin_of_safety(
        self, intrinsic_value: float, current_price: float
    ) -> float:
        """Calculate margin of safety as percentage."""
        if intrinsic_value == 0:
            return -100.0
        return ((intrinsic_value - current_price) / intrinsic_value) * 100

    def summarize(
        self, ticker: str, company_name: str, current_price: float,
        valuations: list[ValuationResult],
    ) -> ValuationSummary:
        valid = [v for v in valuations if v.intrinsic_value_per_share and v.intrinsic_value_per_share > 0]

        avg_iv = (
            sum(v.intrinsic_value_per_share for v in valid) / len(valid)
            if valid else None
        )
        avg_mos = (
            self.calculate_margin_of_safety(avg_iv, current_price)
            if avg_iv else None
        )

        overall = self._verdict_from_mos(avg_mos) if avg_mos is not None else "insufficient_data"

        return ValuationSummary(
            ticker=ticker,
            company_name=company_name,
            current_price=current_price,
            valuations=valuations,
            average_intrinsic_value=round(avg_iv, 2) if avg_iv else None,
            average_margin_of_safety=round(avg_mos, 1) if avg_mos is not None else None,
            overall_verdict=overall,
        )

    def _verdict_from_mos(self, mos: float | None) -> str:
        if mos is None:
            return "insufficient_data"
        if mos >= 25:
            return "undervalued"
        if mos >= 0:
            return "fairly_valued"
        return "overvalued"
```

**Step 4: 运行测试**

```bash
pytest tests/core/analysis/test_valuation.py -v
# Expected: 6 passed
```

---

## Task 3: 提交

```bash
git add .
git commit -m "feat: phase 17 - valuation models (DCF, owner earnings, PE relative) with margin of safety"
```

---

## Review 检查清单

- [ ] DCF 两阶段模型数学计算正确
- [ ] 股东盈余法公式正确（Net Income + D&A - CapEx - WC Change）
- [ ] PE 相对估值使用历史均值和行业均值
- [ ] 安全边际计算正确（正数=低估，负数=高估）
- [ ] 边界条件处理（零FCF、负盈余、零分母）
- [ ] 估值汇总正确平均多种方法结果
- [ ] 所有测试通过
