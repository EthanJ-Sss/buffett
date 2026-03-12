import asyncio
import dataclasses
import json
import logging
from pathlib import Path
import time
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.analysis.scorer import CompanyScorer
from app.core.analysis.valuation import ValuationEngine
from app.core.analysis.risk_checker import RiskChecker
from app.core.llm.client import LLMClient
from app.core.llm.prompt_engine import PromptEngine
from app.db.database import get_session
from app.db.models import AnalysisReportDB
from app.models.analysis import AnalysisRequest, DCFInput
from app.services.data_service import DataService


logger = logging.getLogger(__name__)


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

    def _get_investment_criteria(self) -> str:
        try:
            from app.config import settings
            candidates = [
                Path(settings.knowledge_base_path) / "shared" / "frameworks" / "investment-criteria.json",
                Path("knowledge/shared/frameworks/investment-criteria.json"),
                Path("backend/knowledge/shared/frameworks/investment-criteria.json"),
            ]
            for path in candidates:
                if path.exists():
                    data = json.loads(path.read_text(encoding="utf-8"))
                    return json.dumps(data, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.warning("Failed to load investment criteria: %s", e)
        return "请参考巴菲特四大投资原则：业务质量、财务健康、管理层、估值。"

    async def analyze(self, request: AnalysisRequest) -> dict:
        """Full analysis pipeline."""
        t_total = time.time()
        logger.info("=" * 60)
        logger.info("[analyze] START ticker=%s", request.ticker)
        print(f"\n{'='*60}\n[analyze] START ticker={request.ticker}", flush=True)

        # Step 1: Data collection
        t0 = time.time()
        if request.uploaded_data:
            logger.info("[analyze][Step 1] 使用用户上传数据")
            print("[analyze][Step 1] 使用用户上传数据 (跳过 yfinance)", flush=True)
            quote = self.data_service.quote_from_upload(request.uploaded_data)
            metrics = self.data_service.metrics_from_upload(request.uploaded_data)
            manual_data = request.uploaded_data.management_scores or request.manual_data
            logger.info("[analyze][Step 1] 上传数据加载完成 (%.1fs) — name=%s price=%.2f",
                         time.time() - t0, quote.name, quote.price)
            print(f"[analyze][Step 1] 上传数据: {quote.name} price={quote.price} ({time.time()-t0:.1f}s)", flush=True)
        else:
            manual_data = request.manual_data
            logger.info("[analyze][Step 1] 获取行情数据...")
            quote = self.data_service.get_quote(request.ticker)
            logger.info("[analyze][Step 1] get_quote 完成 (%.1fs) — name=%s price=%.2f is_mock=%s",
                         time.time() - t0, quote.name, quote.price, quote.is_mock)
            print(f"[analyze][Step 1] get_quote: {quote.name} price={quote.price} is_mock={quote.is_mock} ({time.time()-t0:.1f}s)", flush=True)

            t0 = time.time()
            logger.info("[analyze][Step 1] 获取财务指标...")
            metrics = self.data_service.get_key_metrics(request.ticker)
            logger.info("[analyze][Step 1] get_key_metrics 完成 (%.1fs) — roe=%s fcf=%s is_mock=%s",
                         time.time() - t0, metrics.roe, metrics.free_cash_flow, metrics.is_mock)
            print(f"[analyze][Step 1] get_key_metrics: roe={metrics.roe} is_mock={metrics.is_mock} ({time.time()-t0:.1f}s)", flush=True)

        # Step 2: Quantitative scoring
        t0 = time.time()
        logger.info("[analyze][Step 2] 定量评分...")
        scores = self.scorer.score_overall(
            quote, metrics, manual_data
        )
        logger.info("[analyze][Step 2] 评分完成 (%.1fs) — overall=%.0f", time.time() - t0, scores.overall_score)

        # Step 3: Valuation
        t0 = time.time()
        logger.info("[analyze][Step 3] 估值计算...")
        shares = quote.shares_outstanding or (
            quote.market_cap / quote.price if quote.price > 0 else 1
        )

        actual_growth = metrics.revenue_growth or metrics.earnings_growth
        if actual_growth is not None:
            growth_rate = max(0.02, min(0.20, actual_growth))
        else:
            growth_rate = 0.08

        dcf_result = self.valuation.dcf_valuation(
            DCFInput(
                free_cash_flow=metrics.free_cash_flow or 0,
                shares_outstanding=shares,
                growth_rate=growth_rate,
            ),
            current_price=quote.price,
        )

        pe_result = None
        if quote.pe_ratio and quote.pe_ratio > 0:
            eps = quote.price / quote.pe_ratio
            historical_pe = quote.forward_pe or quote.pe_ratio
            fair_historical = min(historical_pe, quote.pe_ratio) * 0.9 + max(historical_pe, quote.pe_ratio) * 0.1
            pe_result = self.valuation.pe_relative_valuation(
                current_pe=quote.pe_ratio,
                historical_avg_pe=fair_historical,
                industry_avg_pe=25.0,
                current_price=quote.price,
                eps=eps,
            )

        oe_result = None
        if (metrics.net_income and metrics.net_income > 0
                and metrics.depreciation is not None
                and metrics.capex is not None):
            oe_result = self.valuation.owner_earnings_valuation(
                net_income=metrics.net_income,
                depreciation=metrics.depreciation,
                capex=metrics.capex,
                working_capital_change=metrics.working_capital_change or 0,
                shares_outstanding=shares,
                current_price=quote.price,
            )

        valuations = [v for v in [dcf_result, pe_result, oe_result] if v]
        valuation_summary = self.valuation.summarize(
            quote.ticker, quote.name, quote.price, valuations
        )
        logger.info("[analyze][Step 3] 估值完成 (%.1fs) — methods=%d verdict=%s",
                     time.time() - t0, len(valuations), valuation_summary.overall_verdict)
        print(f"[analyze][Step 3] 估值完成: {len(valuations)} methods ({time.time()-t0:.1f}s)", flush=True)

        # Step 4: Risk check
        t0 = time.time()
        risks = self.risk_checker.check_all(metrics)
        triggered = [r.label for r in risks if r.triggered]
        logger.info("[analyze][Step 4] 风险检查完成 (%.1fs) — total=%d triggered=%s",
                     time.time() - t0, len(risks), triggered or "无")

        # Step 5: AI qualitative analysis
        t0 = time.time()
        logger.info("[analyze][Step 5] 准备 AI 分析...")
        financial_data_str = self._format_financial_data(quote, metrics, scores)
        investment_criteria_str = self._get_investment_criteria()
        logger.info("[analyze][Step 5] 投资标准加载: %d字符", len(investment_criteria_str))

        system_prompt = self.prompt_engine.assemble(
            persona="analyst",
            task="company-analysis",
            task_params={
                "company_name": quote.name,
                "ticker": quote.ticker,
                "financial_data": financial_data_str,
                "investment_criteria": investment_criteria_str,
            },
            financial_data="",
        )

        logger.info("[analyze][Step 5] system_prompt 长度=%d, 开始调用 LLM...", len(system_prompt))
        print(f"[analyze][Step 5] 开始 LLM 调用 (model={self.llm.model})...", flush=True)
        ai_analysis_status = "success"
        LLM_TIMEOUT = 120
        try:
            ai_response = await asyncio.wait_for(
                self.llm.chat(
                    system_prompt=system_prompt,
                    user_message=(
                        f"请对 {quote.name} ({quote.ticker}) 进行深度分析。"
                        f"请用中文回答，严格按照任务模板的输出格式。"
                    ),
                    max_tokens=4000,
                ),
                timeout=LLM_TIMEOUT,
            )
            llm_elapsed = time.time() - t0
            if not ai_response.content or len(ai_response.content.strip()) < 50:
                ai_analysis_status = "empty"
                logger.warning("[analyze][Step 5] LLM 返回内容过短 (%.1fs) len=%d",
                               llm_elapsed, len(ai_response.content or ""))
            else:
                logger.info("[analyze][Step 5] LLM 完成 (%.1fs) — content_len=%d",
                             llm_elapsed, len(ai_response.content))
            print(f"[analyze][Step 5] LLM 完成 ({llm_elapsed:.1f}s) status={ai_analysis_status}", flush=True)
        except asyncio.TimeoutError:
            llm_elapsed = time.time() - t0
            logger.error("[analyze][Step 5] LLM 调用超时 (%.1fs > %ds)", llm_elapsed, LLM_TIMEOUT)
            print(f"[analyze][Step 5] LLM 超时! ({llm_elapsed:.1f}s)", flush=True)
            ai_analysis_status = "failed"
            from app.core.llm.client import LLMResponse
            ai_response = LLMResponse(
                content=(
                    f"## AI 分析暂时不可用\n\n"
                    f"LLM 调用超时（{LLM_TIMEOUT}秒），可能是网络问题或模型服务繁忙。\n\n"
                    f"请参考上方的量化评分和风险提示进行初步判断。"
                )
            )
        except Exception as e:
            llm_elapsed = time.time() - t0
            logger.exception("[analyze][Step 5] LLM 调用失败 (%.1fs): %s", llm_elapsed, e)
            print(f"[analyze][Step 5] LLM 失败! ({llm_elapsed:.1f}s): {e}", flush=True)
            ai_analysis_status = "failed"
            from app.core.llm.client import LLMResponse
            ai_response = LLMResponse(
                content=(
                    f"## AI 分析暂时不可用\n\n"
                    f"错误信息: {e}\n\n"
                    f"请参考上方的量化评分和风险提示进行初步判断。"
                )
            )

        # Step 6: Assemble report
        report_id = str(uuid.uuid4())
        report_data = {
            "id": report_id,
            "ticker": quote.ticker,
            "company_name": quote.name,
            "quote": dataclasses.asdict(quote),
            "scores": scores.model_dump(),
            "valuation": valuation_summary.model_dump(),
            "risks": [r.model_dump() for r in risks],
            "ai_analysis": ai_response.content,
            "ai_analysis_status": ai_analysis_status,
            "data_is_mock": quote.is_mock or metrics.is_mock,
            "created_at": datetime.utcnow().isoformat(),
        }

        # Save to DB
        async for session in get_session():
            db_report = AnalysisReportDB(
                id=report_id,
                ticker=quote.ticker,
                company_name=quote.name,
                overall_score=scores.overall_score,
                report_data=report_data,
            )
            session.add(db_report)
            await session.commit()
            break

        total_elapsed = time.time() - t_total
        logger.info("[analyze] DONE id=%s (总耗时 %.1fs) ai_status=%s is_mock=%s",
                     report_id, total_elapsed, ai_analysis_status, quote.is_mock or metrics.is_mock)
        logger.info("=" * 60)
        print(f"[analyze] DONE ({total_elapsed:.1f}s) ai_status={ai_analysis_status}\n{'='*60}", flush=True)
        return report_data

    async def get_report(self, report_id: str) -> dict | None:
        async for session in get_session():
            stmt = select(AnalysisReportDB).where(AnalysisReportDB.id == report_id)
            result = await session.execute(stmt)
            report_db = result.scalar_one_or_none()
            if report_db:
                return report_db.report_data
        return None

    async def list_reports(self) -> list[dict]:
        async for session in get_session():
            stmt = select(AnalysisReportDB).order_by(AnalysisReportDB.created_at.desc())
            result = await session.execute(stmt)
            reports_db = result.scalars().all()
            
            return [
                {
                    "id": r.id,
                    "ticker": r.ticker,
                    "company_name": r.company_name,
                    "overall_score": r.overall_score,
                    "created_at": r.created_at.isoformat(),
                }
                for r in reports_db
            ]
        return []

    def _format_financial_data(self, quote, metrics, scores) -> str:
        fcf_str = f"{metrics.free_cash_flow:,.0f}" if metrics.free_cash_flow is not None else "N/A"
        growth_str = f"{metrics.revenue_growth * 100:.1f}%" if metrics.revenue_growth is not None else "N/A"
        return (
            f"公司: {quote.name} ({quote.ticker})\n"
            f"股价: {quote.price} {quote.currency}\n"
            f"市值: {quote.market_cap:,.0f}\n"
            f"PE: {quote.pe_ratio or 'N/A'}\n"
            f"行业: {quote.sector} / {quote.industry}\n"
            f"ROE: {metrics.roe or 'N/A'}%\n"
            f"净利润率: {metrics.net_margin or 'N/A'}%\n"
            f"负债/权益: {metrics.debt_to_equity or 'N/A'}\n"
            f"流动比率: {metrics.current_ratio or 'N/A'}\n"
            f"自由现金流: {fcf_str}\n"
            f"收入增长: {growth_str}\n"
            f"巴菲特-芒格综合评分: {scores.overall_score:.0f}/100\n"
        )
