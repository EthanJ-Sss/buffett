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

        # Revenue growth: revenue_growth is a decimal (0.10 = 10%), target is 10%
        if metrics.revenue_growth is not None:
            growth_pct = metrics.revenue_growth * 100
            growth_score = min(100, max(0, (growth_pct / 10) * 100))
        else:
            growth_pct = None
            growth_score = 50
        criteria.append(CriterionResult(
            name="revenue_growth", label="收入增长",
            score=growth_score, value=metrics.revenue_growth,
            explanation=f"收入增长: {growth_pct:.1f}%" if growth_pct is not None else "数据不可用",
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
