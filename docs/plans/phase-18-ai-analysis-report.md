# Phase 18: AI 定性分析与报告生成

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将量化评分、估值结果和财务数据注入 LLM，生成"巴菲特和芒格会怎么看"的 AI 定性分析报告。实现完整的公司分析 API。

**预估时间:** 1天

**依赖:** Phase 9（Prompt 引擎）, Phase 16（评分引擎）, Phase 17（估值模型）

---

## 交付物

- [x] AnalysisService 完成（编排完整分析流程）
- [x] AI 定性分析生成完成（基于 Prompt + 数据）
- [x] 公司分析 API 端点完成（搜索、分析、报告、历史）
- [x] 分析报告数据结构完成
- [x] 单元测试通过

---

## Task 1: AnalysisService 核心服务

**Files:**
- Create: `backend/app/services/analysis_service.py`
- Test: `backend/tests/services/test_analysis_service.py`

**Step 1: 编写测试**

```python
# backend/tests/services/test_analysis_service.py
import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.analysis_service import AnalysisService
from app.models.analysis import AnalysisRequest


@pytest.fixture
def mock_data_service():
    service = MagicMock()
    service.get_quote.return_value = MagicMock(
        ticker="AAPL", name="Apple Inc.", price=190.0,
        market_cap=3e12, pe_ratio=28.0, pb_ratio=45.0,
        dividend_yield=0.005, sector="Technology",
        industry="Consumer Electronics", currency="USD", exchange="NMS",
    )
    service.get_key_metrics.return_value = MagicMock(
        ticker="AAPL", roe=150.0, roa=28.0, net_margin=25.0,
        gross_margin=44.0, debt_to_equity=1.8, current_ratio=1.0,
        free_cash_flow=110e9, revenue_growth=0.08,
        earnings_growth=0.10, capex_to_revenue=3.0,
    )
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 AnalysisService**

```python
# backend/app/services/analysis_service.py
import uuid
from datetime import datetime

from app.core.analysis.scorer import CompanyScorer
from app.core.analysis.valuation import ValuationEngine
from app.core.analysis.risk_checker import RiskChecker
from app.core.llm.client import LLMClient
from app.core.llm.prompt_engine import PromptEngine
from app.models.analysis import AnalysisRequest, DCFInput
from app.services.data_service import DataService


class AnalysisService:
    def __init__(
        self,
        data_service: DataService,
        llm_client: LLMClient,
        prompt_engine: PromptEngine,
    ):
        self.data_service = data_service
        self.llm = llm_client
        self.prompt_engine = prompt_engine
        self.scorer = CompanyScorer()
        self.valuation = ValuationEngine()
        self.risk_checker = RiskChecker()
        self._reports: dict[str, dict] = {}

    async def analyze(self, request: AnalysisRequest) -> dict:
        """Full analysis pipeline."""
        # Step 1: Data collection
        quote = self.data_service.get_quote(request.ticker)
        metrics = self.data_service.get_key_metrics(request.ticker)

        # Step 2: Quantitative scoring
        scores = self.scorer.score_overall(
            quote, metrics, request.manual_data
        )

        # Step 3: Valuation
        shares = quote.market_cap / quote.price if quote.price > 0 else 1

        dcf_result = self.valuation.dcf_valuation(
            DCFInput(
                free_cash_flow=metrics.free_cash_flow or 0,
                shares_outstanding=shares,
            ),
            current_price=quote.price,
        )

        pe_result = None
        if quote.pe_ratio and quote.pe_ratio > 0:
            eps = quote.price / quote.pe_ratio
            pe_result = self.valuation.pe_relative_valuation(
                current_pe=quote.pe_ratio,
                historical_avg_pe=20.0,  # simplified default
                industry_avg_pe=25.0,    # simplified default
                current_price=quote.price,
                eps=eps,
            )

        valuations = [v for v in [dcf_result, pe_result] if v]
        valuation_summary = self.valuation.summarize(
            quote.ticker, quote.name, quote.price, valuations
        )

        # Step 4: Risk check
        risks = self.risk_checker.check_all(metrics)

        # Step 5: AI qualitative analysis
        financial_data_str = self._format_financial_data(quote, metrics, scores)

        system_prompt = self.prompt_engine.assemble(
            persona="analyst",
            task="company-analysis",
            task_params={"company_name": quote.name, "ticker": quote.ticker},
            financial_data=financial_data_str,
        )

        ai_response = await self.llm.chat(
            system_prompt=system_prompt,
            user_message=f"请对 {quote.name} ({quote.ticker}) 进行深度分析。",
        )

        # Step 6: Assemble report
        report_id = str(uuid.uuid4())
        report = {
            "id": report_id,
            "ticker": quote.ticker,
            "company_name": quote.name,
            "quote": quote.__dict__,
            "scores": scores.model_dump(),
            "valuation": valuation_summary.model_dump(),
            "risks": [r.model_dump() for r in risks],
            "ai_analysis": ai_response.content,
            "created_at": datetime.utcnow().isoformat(),
        }

        self._reports[report_id] = report
        return report

    def get_report(self, report_id: str) -> dict | None:
        return self._reports.get(report_id)

    def list_reports(self) -> list[dict]:
        return sorted(
            [
                {
                    "id": r["id"],
                    "ticker": r["ticker"],
                    "company_name": r["company_name"],
                    "overall_score": r["scores"]["overall_score"],
                    "created_at": r["created_at"],
                }
                for r in self._reports.values()
            ],
            key=lambda x: x["created_at"],
            reverse=True,
        )

    def _format_financial_data(self, quote, metrics, scores) -> str:
        return (
            f"公司: {quote.name} ({quote.ticker})\n"
            f"股价: {quote.price} {quote.currency}\n"
            f"市值: {quote.market_cap:,.0f}\n"
            f"PE: {quote.pe_ratio}\n"
            f"行业: {quote.sector} / {quote.industry}\n"
            f"ROE: {metrics.roe}%\n"
            f"净利润率: {metrics.net_margin}%\n"
            f"负债/权益: {metrics.debt_to_equity}\n"
            f"流动比率: {metrics.current_ratio}\n"
            f"自由现金流: {metrics.free_cash_flow:,.0f}\n"
            f"收入增长: {metrics.revenue_growth}\n"
            f"巴菲特-芒格综合评分: {scores.overall_score:.0f}/100\n"
        )
```

**Step 4: 运行测试**

```bash
pytest tests/services/test_analysis_service.py -v
# Expected: 1 passed
```

---

## Task 2: 公司分析 API 路由

**Files:**
- Create: `backend/app/api/routes/analysis.py`

**Step 1: 实现路由**

```python
# backend/app/api/routes/analysis.py
from fastapi import APIRouter, HTTPException

from app.models.analysis import AnalysisRequest

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


def get_analysis_service():
    from app.services.analysis_service import AnalysisService
    from app.services.data_service import DataService
    from app.core.llm.client import LLMClient
    from app.core.llm.prompt_engine import PromptEngine
    from app.core.llm.prompt_loader import PromptLoader
    from app.config import settings

    if not hasattr(get_analysis_service, "_instance"):
        data_service = DataService()
        llm_client = LLMClient(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )
        prompt_loader = PromptLoader(f"{settings.knowledge_base_path}/prompts")
        prompt_engine = PromptEngine(prompt_loader=prompt_loader)
        get_analysis_service._instance = AnalysisService(
            data_service=data_service,
            llm_client=llm_client,
            prompt_engine=prompt_engine,
        )
    return get_analysis_service._instance


@router.get("/search")
async def search_company(q: str):
    from app.services.data_service import DataService
    service = DataService()
    results = service.search_company(q)
    return {"results": results}


@router.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        service = get_analysis_service()
        report = await service.analyze(request)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{report_id}")
async def get_report(report_id: str):
    service = get_analysis_service()
    report = service.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.get("/history")
async def get_analysis_history():
    service = get_analysis_service()
    return {"reports": service.list_reports()}
```

**Step 2: 在 `main.py` 中注册路由**

```python
from app.api.routes.analysis import router as analysis_router
app.include_router(analysis_router)
```

---

## Task 3: 提交

```bash
git add .
git commit -m "feat: phase 18 - AI qualitative analysis, report generation, and analysis API"
```

---

## Review 检查清单

- [ ] 分析流程五步完整（数据采集→评分→估值→风险→AI分析）
- [ ] AI 分析使用正确的 Prompt（分析师人格 + 公司分析任务）
- [ ] 财务数据正确注入 Prompt
- [ ] API 端点与设计文档一致
- [ ] 报告包含所有必要字段
- [ ] 分析历史可查询
- [ ] 所有测试通过
