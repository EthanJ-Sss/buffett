from app.models.analysis import RiskFactor
from app.services.data_service import FinancialMetrics


class RiskChecker:
    def check_all(self, metrics: FinancialMetrics) -> list[RiskFactor]:
        risks = []

        # 1. Excessive Debt
        triggered = metrics.debt_to_equity is not None and metrics.debt_to_equity > 1.0
        risks.append(RiskFactor(
            id="excessive_debt",
            label="高负债",
            severity="high",
            description=f"负债/权益比 ({metrics.debt_to_equity}) 超过 1.0",
            triggered=triggered,
        ))

        # 2. Negative Free Cash Flow
        triggered = metrics.free_cash_flow is not None and metrics.free_cash_flow < 0
        risks.append(RiskFactor(
            id="negative_fcf",
            label="负自由现金流",
            severity="critical",
            description="自由现金流为负，公司可能在烧钱维持运营",
            triggered=triggered,
        ))

        # 3. Declining Revenue
        triggered = metrics.revenue_growth is not None and metrics.revenue_growth < 0
        risks.append(RiskFactor(
            id="declining_revenue",
            label="收入下滑",
            severity="medium",
            description="收入增长率为负，业务可能在萎缩",
            triggered=triggered,
        ))

        # 4. Low ROE
        triggered = metrics.roe is not None and metrics.roe < 10
        risks.append(RiskFactor(
            id="low_roe",
            label="低 ROE",
            severity="medium",
            description=f"ROE ({metrics.roe}) 低于 10%，资本回报率低",
            triggered=triggered,
        ))

        # 5. Low Margins
        triggered = metrics.net_margin is not None and metrics.net_margin < 5
        risks.append(RiskFactor(
            id="low_margins",
            label="低利润率",
            severity="medium",
            description=f"净利润率 ({metrics.net_margin}) 低于 5%，竞争激烈或成本控制不佳",
            triggered=triggered,
        ))

        return risks
