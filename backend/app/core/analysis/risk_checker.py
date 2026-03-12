from app.models.analysis import RiskFactor
from app.services.data_service import FinancialMetrics


class RiskChecker:
    def check_all(self, metrics: FinancialMetrics) -> list[RiskFactor]:
        risks = []

        # 1. Excessive Debt
        de = metrics.debt_to_equity
        triggered = de is not None and de > 1.0
        risks.append(RiskFactor(
            id="excessive_debt",
            label="高负债",
            severity="high",
            description=f"负债/权益比为 {de:.2f}，超过警戒线 1.0" if triggered else f"负债/权益比为 {de:.2f}，处于安全范围" if de is not None else "负债/权益数据不可用",
            triggered=triggered,
        ))

        # 2. Negative Free Cash Flow
        triggered = metrics.free_cash_flow is not None and metrics.free_cash_flow < 0
        risks.append(RiskFactor(
            id="negative_fcf",
            label="负自由现金流",
            severity="critical",
            description="自由现金流为负，公司可能在烧钱维持运营" if triggered else "自由现金流为正",
            triggered=triggered,
        ))

        # 3. Declining Revenue
        triggered = metrics.revenue_growth is not None and metrics.revenue_growth < 0
        risks.append(RiskFactor(
            id="declining_revenue",
            label="收入下滑",
            severity="medium",
            description="收入增长率为负，业务可能在萎缩" if triggered else "收入增长正常",
            triggered=triggered,
        ))

        # 4. Low ROE
        roe = metrics.roe
        triggered = roe is not None and roe < 10
        risks.append(RiskFactor(
            id="low_roe",
            label="低 ROE",
            severity="medium",
            description=f"ROE 为 {roe:.1f}%，低于 10% 警戒线，资本回报率低" if triggered else f"ROE 为 {roe:.1f}%，处于正常水平" if roe is not None else "ROE 数据不可用",
            triggered=triggered,
        ))

        # 5. Low Margins
        nm = metrics.net_margin
        triggered = nm is not None and nm < 5
        risks.append(RiskFactor(
            id="low_margins",
            label="低利润率",
            severity="medium",
            description=f"净利润率为 {nm:.1f}%，低于 5%，竞争激烈或成本控制不佳" if triggered else f"净利润率为 {nm:.1f}%，处于正常水平" if nm is not None else "净利润率数据不可用",
            triggered=triggered,
        ))

        return risks
