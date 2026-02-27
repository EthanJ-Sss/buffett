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
        report_data = {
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
