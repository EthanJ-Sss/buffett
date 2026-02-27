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
