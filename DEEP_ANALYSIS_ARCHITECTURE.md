# 公司深度分析 — 框架逻辑与架构文档

> 文档版本：v1.0 | 最后更新：2026-03-02  
> 范围：后端分析管道 + 前端展示层的完整实现

---

## 目录

1. [总体架构概览](#1-总体架构概览)
2. [完整数据流](#2-完整数据流)
3. [后端实现详解](#3-后端实现详解)
   - 3.1 [API 层](#31-api-层)
   - 3.2 [AnalysisService 分析管道](#32-analysisservice-分析管道)
   - 3.3 [DataService 数据源层](#33-dataservice-数据源层)
   - 3.4 [CompanyScorer 四维评分](#34-companyscorer-四维评分)
   - 3.5 [ValuationEngine 估值引擎](#35-valuationengine-估值引擎)
   - 3.6 [RiskChecker 风险检查](#36-riskchecker-风险检查)
   - 3.7 [PromptEngine + LLM 定性分析](#37-promptengine--llm-定性分析)
4. [前端实现详解](#4-前端实现详解)
   - 4.1 [页面入口 analysis/page.tsx](#41-页面入口)
   - 4.2 [AIAnalysis 巴菲特芒格视角](#42-aianalysis-巴菲特芒格视角)
   - 4.3 [FinancialChart 财务趋势图](#43-financialchart-财务趋势图)
   - 4.4 [ValuationPanel 内在价值估算](#44-valuationpanel-内在价值估算)
   - 4.5 [MoatRadar 护城河雷达](#45-moatradar-护城河雷达)
   - 4.6 [ScoreCard 与 RiskFactors](#46-scorecard-与-riskfactors)
5. [后端返回的完整报告结构](#5-后端返回的完整报告结构)
6. [已知问题与根因分析](#6-已知问题与根因分析)
   - 6.1 [问题一：巴菲特芒格视角不显示](#61-问题一巴菲特芒格视角不显示)
   - 6.2 [问题二：内在价值数据错误](#62-问题二内在价值数据错误)
   - 6.3 [问题三：财务趋势只有增长性显示](#63-问题三财务趋势只有增长性显示)
7. [优化方向与建议](#7-优化方向与建议)
   - 7.1 [数据准确性优化](#71-数据准确性优化)
   - 7.2 [分析正确性优化](#72-分析正确性优化)
   - 7.3 [架构健壮性优化](#73-架构健壮性优化)

---

## 1. 总体架构概览

```
┌─────────────────────────────────────────────────────────────────────┐
│                          前端 (Next.js)                              │
│  ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌───────────────┐  │
│  │ AIAnalysis │  │ Financial  │  │ Moat     │  │ Valuation     │  │
│  │ (巴菲特视角)│  │ Chart      │  │ Radar   │  │ Panel         │  │
│  └─────┬──────┘  └─────┬──────┘  └────┬─────┘  └──────┬────────┘  │
│        │               │              │               │            │
│        └───────────────┼──────────────┼───────────────┘            │
│                        ▼                                            │
│              analysis/page.tsx (数据分发)                            │
│                  │              │                                    │
│    analysisAPI.analyze()   financialAPI.getHistory()                │
└─────────┬────────────────────────┬──────────────────────────────────┘
          │ POST /api/analysis     │ GET /api/financial
          │      /analyze          │     /history/{ticker}
          ▼                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        后端 (FastAPI)                                │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │               AnalysisService (分析管道)                      │   │
│  │                                                              │   │
│  │  Step 1: DataService.get_quote() + get_key_metrics()         │   │
│  │  Step 2: CompanyScorer.score_overall()  ──── 四维评分         │   │
│  │  Step 3: ValuationEngine.dcf + pe_relative  ── 估值          │   │
│  │  Step 4: RiskChecker.check_all()  ────────── 风险检测        │   │
│  │  Step 5: PromptEngine + LLM  ─────────────── AI定性分析      │   │
│  │  Step 6: 组装报告 → DB 持久化 → 返回                         │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                        │                                            │
│              ┌─────────┼─────────┐                                  │
│              ▼         ▼         ▼                                  │
│         yfinance    OpenAI    SQLite                                │
└─────────────────────────────────────────────────────────────────────┘
```

### 核心文件清单

| 层 | 文件 | 职责 |
|---|---|---|
| API | `backend/app/api/routes/analysis.py` | 分析相关路由 (search/analyze/report/history) |
| API | `backend/app/api/routes/financial.py` | 财务数据路由 (quote/financials/metrics/history) |
| 服务 | `backend/app/services/analysis_service.py` | 分析管道编排（6 步 pipeline） |
| 服务 | `backend/app/services/data_service.py` | yfinance 数据获取与计算 |
| 核心 | `backend/app/core/analysis/scorer.py` | 四维评分（业务/财务/管理/估值） |
| 核心 | `backend/app/core/analysis/valuation.py` | DCF + PE 相对估值 |
| 核心 | `backend/app/core/analysis/risk_checker.py` | 5 项风险规则检测 |
| 核心 | `backend/app/core/llm/prompt_engine.py` | 六层 Prompt 组装引擎 |
| 核心 | `backend/app/core/llm/client.py` | OpenAI 兼容 LLM 客户端 |
| 模型 | `backend/app/models/analysis.py` | 所有 Pydantic 数据模型 |
| 前端 | `frontend/src/app/analysis/page.tsx` | 分析页面入口 |
| 前端 | `frontend/src/components/analysis/ai-analysis.tsx` | 巴菲特芒格视角展示 |
| 前端 | `frontend/src/components/analysis/financial-chart.tsx` | 财务趋势三 Tab 图表 |
| 前端 | `frontend/src/components/analysis/valuation-panel.tsx` | 内在价值估算面板 |
| 前端 | `frontend/src/components/analysis/moat-radar.tsx` | 护城河雷达图 |
| 前端 | `frontend/src/lib/api.ts` | API 调用封装层 |

---

## 2. 完整数据流

### 2.1 用户触发分析

```
用户输入 "AAPL" → 点击分析
    │
    ├── (1) POST /api/analysis/analyze { ticker: "AAPL" }
    │       → AnalysisService.analyze()
    │       → 返回完整 report 对象（含 scores, valuation, risks, ai_analysis）
    │
    └── (2) GET /api/financial/history/AAPL?period=10y
            → DataService.get_history()
            → 返回 OHLCV 价格历史数据
```

### 2.2 数据在前端的分发

```
report ──→ ScoreCard      (report.scores)
       ──→ AIAnalysis     (report.ai_analysis)        ← 巴菲特芒格视角
       ──→ MoatRadar      (report.scores.dimensions)
       ──→ ValuationPanel  (report.quote.price + report.valuation.valuations)
       ──→ RiskFactors    (report.risks)

history ──→ aggregateHistoryByYear() ──→ FinancialChart   ← ⚠️ 问题所在
```

---

## 3. 后端实现详解

### 3.1 API 层

**文件**: `backend/app/api/routes/analysis.py`

```python
# 单例模式创建分析服务
def get_analysis_service():
    if not hasattr(get_analysis_service, "_instance"):
        data_service = DataService()
        llm_client = LLMClient(api_key=..., model=..., base_url=...)
        prompt_loader = PromptLoader(f"{settings.knowledge_base_path}/prompts")
        prompt_engine = PromptEngine(prompt_loader=prompt_loader)
        get_analysis_service._instance = AnalysisService(
            data_service, llm_client, prompt_engine
        )
    return get_analysis_service._instance

# 核心路由
POST /api/analysis/analyze     → analyze_company(request: AnalysisRequest)
GET  /api/analysis/search      → search_company(q: str)
GET  /api/analysis/report/{id} → get_report(report_id: str)
GET  /api/analysis/history     → get_analysis_history()
```

**配置依赖**: `settings.openai_api_key`, `settings.openai_model`, `settings.openai_base_url`, `settings.knowledge_base_path`

---

### 3.2 AnalysisService 分析管道

**文件**: `backend/app/services/analysis_service.py`

六步管道流程：

```
Step 1: 数据收集
    ├── data_service.get_quote(ticker)      → CompanyQuote（行情）
    └── data_service.get_key_metrics(ticker) → FinancialMetrics（核心指标）

Step 2: 定量评分
    └── scorer.score_overall(quote, metrics, manual_data) → OverallScore

Step 3: 估值
    ├── valuation.dcf_valuation(DCFInput, price)       → ValuationResult
    ├── valuation.pe_relative_valuation(PE参数, price)  → ValuationResult（条件触发）
    └── valuation.summarize(...)                        → ValuationSummary

Step 4: 风险检查
    └── risk_checker.check_all(metrics) → list[RiskFactor]

Step 5: AI 定性分析
    ├── _format_financial_data()       → 财务数据文本
    ├── _get_investment_criteria()     → 投资框架 JSON
    ├── prompt_engine.assemble(persona="analyst", task="company-analysis", ...)
    └── llm.chat(system_prompt, user_message) → LLMResponse

Step 6: 组装报告 + 持久化到 SQLite
```

**关键代码细节**:

```python
# DCF 输入：股数通过 市值/股价 推算
shares = quote.market_cap / quote.price if quote.price > 0 else 1

dcf_result = self.valuation.dcf_valuation(
    DCFInput(
        free_cash_flow=metrics.free_cash_flow or 0,
        shares_outstanding=shares,
    ),
    current_price=quote.price,
)

# PE 相对估值：历史/行业 PE 均为硬编码常量
if quote.pe_ratio and quote.pe_ratio > 0:
    eps = quote.price / quote.pe_ratio
    pe_result = self.valuation.pe_relative_valuation(
        current_pe=quote.pe_ratio,
        historical_avg_pe=20.0,   # ⚠️ 硬编码
        industry_avg_pe=25.0,     # ⚠️ 硬编码
        current_price=quote.price,
        eps=eps,
    )
```

---

### 3.3 DataService 数据源层

**文件**: `backend/app/services/data_service.py`

**数据源**: yfinance 库（Yahoo Finance 非官方 API）

#### CompanyQuote 数据结构

| 字段 | 来源 | 说明 |
|---|---|---|
| `ticker` | 参数 | 股票代码 |
| `name` | `info.longName` | 公司全称 |
| `price` | `info.currentPrice` | 当前股价 |
| `market_cap` | `info.marketCap` | 市值 |
| `pe_ratio` | `info.trailingPE` | 市盈率（TTM） |
| `pb_ratio` | `info.priceToBook` | 市净率 |
| `dividend_yield` | `info.dividendYield` | 股息率 |
| `sector` | `info.sector` | 行业大类 |
| `industry` | `info.industry` | 细分行业 |
| `currency` | `info.currency` | 货币单位 |
| `exchange` | `info.exchange` | 交易所 |

#### FinancialMetrics 数据结构

| 字段 | 计算方式 | 说明 |
|---|---|---|
| `roe` | `Net Income / Stockholders Equity × 100` | 净资产收益率 |
| `roa` | `Net Income / Total Assets × 100` | 总资产收益率 |
| `net_margin` | `Net Income / Total Revenue × 100` | 净利润率 |
| `gross_margin` | `Gross Profit / Total Revenue × 100` | 毛利率 |
| `debt_to_equity` | `Total Debt / Stockholders Equity` | 负债/权益比 |
| `current_ratio` | `Current Assets / Current Liabilities` | 流动比率 |
| `free_cash_flow` | `Operating Cash Flow - |Capital Expenditure|` | 自由现金流 |
| `revenue_growth` | `info.revenueGrowth`（直接读取） | 收入增长率 |
| `earnings_growth` | `info.earningsGrowth`（直接读取） | 盈利增长率 |
| `capex_to_revenue` | `|Capital Expenditure| / Total Revenue × 100` | 资本支出/收入占比 |

**数据来源映射**:
- 损益表: `stock.income_stmt` → Net Income, Total Revenue, Gross Profit
- 资产负债表: `stock.balance_sheet` → Total Assets, Stockholders Equity, Total Debt, Current Assets/Liabilities
- 现金流量表: `stock.cashflow` → Operating Cash Flow, Capital Expenditure
- 基础信息: `stock.info` → revenueGrowth, earningsGrowth, PE, PB 等

**⚠️ Mock 数据回退机制**:

当 yfinance 获取失败时，`get_quote` 和 `get_key_metrics` 均返回硬编码的 Mock 数据：

```python
# get_quote 失败时返回
CompanyQuote(price=150.0, market_cap=2000000000000, pe_ratio=25.0, ...)

# get_key_metrics 失败时返回
FinancialMetrics(roe=25.0, net_margin=20.0, free_cash_flow=50000000000, ...)
```

调用方无法区分真实数据与 Mock 数据，这是一个严重的隐患。

---

### 3.4 CompanyScorer 四维评分

**文件**: `backend/app/core/analysis/scorer.py`

#### 权重分配

| 维度 | 权重 | 包含指标 |
|---|---|---|
| 业务质量 (business_quality) | 30% | ROE、净利润率、收入增长 |
| 财务健康 (financial_health) | 25% | 负债/权益比、流动比率、自由现金流、资本支出/收入 |
| 管理层质量 (management_quality) | 20% | 手动输入或默认 50 分 |
| 估值水平 (valuation) | 25% | PE、PB、股东盈余收益率 |

#### 评分等级

| 分数范围 | 等级 | 标签 |
|---|---|---|
| 80-100 | EXCELLENT | 优秀 |
| 60-79 | GOOD | 良好 |
| 40-59 | AVERAGE | 一般 |
| 20-39 | POOR | 较差 |
| 0-19 | TERRIBLE | 很差 |

#### 各维度评分算法

**业务质量 (score_business_quality)**:

| 指标 | 算法 | 基准值 | 说明 |
|---|---|---|---|
| ROE | `min(100, roe / 15 × 100)` | 15% | ROE 达到 15% 即满分 |
| 净利润率 | `min(100, net_margin / 20 × 100)` | 20% | 净利率达到 20% 即满分 |
| 收入增长 | `min(100, max(0, revenue_growth × 100 / 10 × 100))` | 10% | ⚠️ 存在量纲问题（见下文） |

⚠️ **收入增长评分缺陷**: `revenue_growth` 来自 yfinance 的 `info.revenueGrowth`，通常为小数（如 0.1 表示 10%）。评分公式 `revenue_growth * 100 / 10 * 100` 等效于 `revenue_growth * 1000`。当 revenue_growth = 0.1 时，得分 = 100（刚好满分）；当 revenue_growth = 0.05 时，得分 = 50。虽然外层有 `min(100, ...)` 保护，但语义不清晰，且当增长率为 0 时，默认给 50 分。

**财务健康 (score_financial_health)**:

| 指标 | 算法 | 基准值 | 说明 |
|---|---|---|---|
| 负债/权益 | `max(0, 100 - debt_to_equity / 0.5 × 50)` | 0.5 | 负债权益比为 0 时满分，超过 1.0 时得 0 |
| 流动比率 | `min(100, current_ratio / 1.5 × 100)` | 1.5 | 流动比率 1.5 时满分 |
| 自由现金流 | FCF > 0 → 80分，否则 20分 | — | 二元判断 |
| 资本支出/收入 | `max(0, 100 - capex_to_revenue / 50 × 100)` | 50% | 资本支出占收入比越低越好 |

**管理层质量 (score_management_quality)**:

- 有 `manual_data` 时：取 `capital_allocation`, `shareholder_friendly`, `insider_ownership`, `candor` 四项平均
- 无 `manual_data` 时：**固定 50 分**，占综合评分 20% → 恒定贡献 10 分

**估值水平 (score_valuation)**:

| 指标 | 算法 | 说明 |
|---|---|---|
| PE | `max(0, 100 - pe_ratio / 30 × 50)` | PE 为 0 时满分，PE=60 时为 0 |
| PB | `max(0, 100 - pb_ratio / 5 × 50)` | PB 为 0 时满分，PB=10 时为 0 |
| 盈余收益率 | `min(100, (1/PE) × 100 × 10)` | 1/PE × 1000，PE=10 时满分 |

---

### 3.5 ValuationEngine 估值引擎

**文件**: `backend/app/core/analysis/valuation.py`

#### 3.5.1 DCF 两阶段现金流折现模型

**输入参数 (DCFInput)**:

| 参数 | 默认值 | 说明 |
|---|---|---|
| `free_cash_flow` | — | 当前年度自由现金流 |
| `growth_rate` | 8% | 高增长期增长率 |
| `terminal_growth_rate` | 3% | 永续增长率 |
| `discount_rate` | 10% | 折现率（WACC） |
| `high_growth_years` | 10 | 高增长期年数 |
| `shares_outstanding` | 1 | 总股数 |

**计算流程**:

```
阶段一（高增长期，10年）:
  FCF₁ = FCF₀ × (1 + growth_rate)
  FCF₂ = FCF₁ × (1 + growth_rate)
  ...
  PV(阶段一) = Σ FCFₜ / (1 + discount_rate)^t

阶段二（永续期）:
  Terminal FCF = FCF₁₀ × (1 + terminal_growth_rate)
  Terminal Value = Terminal FCF / (discount_rate - terminal_growth_rate)
  PV(永续) = Terminal Value / (1 + discount_rate)^10

总企业价值 = PV(阶段一) + PV(永续)
每股内在价值 = 总企业价值 / shares_outstanding
安全边际 = (内在价值 - 当前股价) / 内在价值 × 100%
```

**判断标准**:
- 安全边际 ≥ 25%: **低估 (undervalued)**
- 安全边际 ≥ 0%: **合理 (fairly_valued)**
- 安全边际 < 0%: **高估 (overvalued)**

**⚠️ 当 FCF ≤ 0 时**，直接返回内在价值 = 0，`margin_of_safety = null`，`verdict = "n/a"`。

#### 3.5.2 PE 相对估值

```
公允 PE = (历史平均 PE + 行业平均 PE) / 2
       = (20 + 25) / 2 = 22.5   ← ⚠️ 两个参数均为硬编码
公允价值 = 公允 PE × EPS
EPS = 当前股价 / 当前 PE
安全边际 = (公允价值 - 当前股价) / 公允价值 × 100%
```

**⚠️ 仅在 `pe_ratio > 0` 时触发**。历史 PE 和行业 PE 均为常量，不随公司和行业变化。

#### 3.5.3 股东盈余法（Owner Earnings） — 已实现但未接入

```python
owner_earnings = net_income + depreciation - capex - working_capital_change
intrinsic_value = owner_earnings / required_return
per_share = intrinsic_value / shares_outstanding
```

此方法已在 `ValuationEngine` 中实现，但 `AnalysisService.analyze()` 中**从未调用**。

#### 3.5.4 汇总逻辑 (summarize)

- 过滤有效估值结果（`intrinsic_value_per_share > 0`）
- 计算有效估值的平均内在价值和平均安全边际
- 生成 `ValuationSummary` 返回给前端

---

### 3.6 RiskChecker 风险检查

**文件**: `backend/app/core/analysis/risk_checker.py`

5 项硬编码规则：

| 风险项 | ID | 触发条件 | 严重度 |
|---|---|---|---|
| 高负债 | `excessive_debt` | debt_to_equity > 1.0 | high |
| 负自由现金流 | `negative_fcf` | free_cash_flow < 0 | critical |
| 收入下滑 | `declining_revenue` | revenue_growth < 0 | medium |
| 低 ROE | `low_roe` | roe < 10% | medium |
| 低利润率 | `low_margins` | net_margin < 5% | medium |

每项风险始终返回（无论是否触发），前端通过 `triggered` 字段判断高亮显示。

---

### 3.7 PromptEngine + LLM 定性分析

**Prompt 六层组装**:

```
Layer 1: system-base.md
    → "你是巴菲特 & 芒格投资模拟器的 AI 助手..."

Layer 2: personas/analyst.md
    → "你是一位严谨的金融分析师，专注于巴菲特和芒格的框架..."

Layer 3: tasks/company-analysis.md
    → "请基于以下数据和框架，对 {company_name} ({ticker}) 进行深度分析..."
    → 包含 financial_data（格式化的财务指标文本）
    → 包含 investment_criteria（投资标准 JSON 或默认文本）

Layer 4: RAG 上下文（本流程未使用）

Layer 5: 财务数据（本流程传入空字符串，因 Layer 3 已包含）

Layer 6: 输出格式指令
    → "使用 Markdown 格式、引用语录用 > 格式..."
```

**Prompt 中要求的输出结构**:

```markdown
1. 总体评价（巴菲特/芒格视角）
2. 四维评分（每个维度分数 + 理由）
3. 护城河分析（类型、宽度、趋势）
4. 关键风险
5. 内在价值估算（DCF + 相对估值）
6. 投资建议（买入/持有/回避）
7. 巴菲特和芒格可能的看法
```

**financial_data 格式化内容**:

```
公司: Apple Inc. (AAPL)
股价: 178.72 USD
市值: 2,800,000,000,000
PE: 29.5
行业: Technology / Consumer Electronics
ROE: 156.0%
净利润率: 25.3%
负债/权益: 1.87
流动比率: 1.07
自由现金流: 111,443,000,000
收入增长: 2.1%
巴菲特-芒格综合评分: 58/100
```

**⚠️ LLM 调用失败处理**:

```python
except Exception as e:
    ai_response = LLMResponse(
        content=f"AI analysis temporarily unavailable (Error: {e}). "
                f"Please refer to the quantitative scores and risk alerts."
    )
```

失败时不会抛异常，而是将错误信息文本作为 `ai_analysis` 返回。前端 `AIAnalysis` 组件会通过 `ReactMarkdown` 渲染这段文本。

**investment-criteria.json 路径问题**:

```python
path = Path("knowledge/shared/frameworks/investment-criteria.json")
```

使用相对路径，依赖运行时的当前工作目录（CWD）。如果后端不是从 `backend/` 目录启动，文件可能找不到，此时回退到默认文本：`"请参考巴菲特四大投资原则：业务质量、财务健康、管理层、估值。"`

---

## 4. 前端实现详解

### 4.1 页面入口

**文件**: `frontend/src/app/analysis/page.tsx`

**状态管理**:

| State | 类型 | 用途 |
|---|---|---|
| `ticker` | `string` | 用户输入的股票代码 |
| `report` | `any` | `/api/analysis/analyze` 返回的完整报告 |
| `history` | `any[]` | `/api/financial/history` 返回的 OHLCV 历史数据 |
| `isLoading` | `boolean` | 加载状态 |
| `error` | `string \| null` | 错误信息 |
| `logs` | `string[]` | 分析进度日志 |

**核心函数 `handleAnalyze`**:

```
1. POST /api/analysis/analyze  → report
2. GET  /api/financial/history  → history (OHLCV)
3. 数据分发给各子组件
```

**⚠️ 关键问题 — `aggregateHistoryByYear` 函数**:

```typescript
function aggregateHistoryByYear(history: any[]) {
  // 按年聚合 OHLCV 价格数据
  return ... {
    date: year,
    revenue: Math.round(avgClose * avgVolume),  // ⚠️ 股价×成交量 ≠ 公司收入
    netIncome: Math.round(avgClose),             // ⚠️ 股价 ≠ 净利润
  }
}
```

这个函数将股价历史数据"伪装"成财务数据，是财务趋势图数据错误的根源。它只产出 `revenue` 和 `netIncome` 两个字段，**不产出 `roe` 和 `debtToEquity`**，导致盈利能力和财务健康 Tab 为空。

**组件布局**:

```
┌──────────────────────────────────────────────────────────┐
│  Top Row                                                  │
│  ┌─ ScoreCard ──┐  ┌─ AIAnalysis (巴菲特芒格视角) ──────┐│
│  │  + RiskFactors│  │                                     ││
│  └──────────────┘  └─────────────────────────────────────┘│
│                                                            │
│  Middle Row                                                │
│  ┌─ MoatRadar ─┐  ┌─ FinancialChart (财务趋势 10年) ────┐│
│  │              │  │                                      ││
│  └──────────────┘  └─────────────────────────────────────┘│
│                                                            │
│  Bottom Row                                                │
│  ┌─ ValuationPanel (内在价值估算) ──────────────────────┐ │
│  │                                                       │ │
│  └───────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

---

### 4.2 AIAnalysis 巴菲特芒格视角

**文件**: `frontend/src/components/analysis/ai-analysis.tsx`

**Props**: `{ content: string }`

**逻辑**:
- `content` 有内容 → 使用 `ReactMarkdown` + `remarkGfm` 渲染 Markdown
- `content` 为空/falsy → 显示占位文案："AI 分析正在生成中，或者暂时不可用"

**数据来源**: `report.ai_analysis` — 由后端 LLM 生成的 Markdown 文本。

---

### 4.3 FinancialChart 财务趋势图

**文件**: `frontend/src/components/analysis/financial-chart.tsx`

**Props**: `{ data: FinancialData[] }`

**三个 Tab**:

| Tab | 数据字段 | 图表类型 | 当前状态 |
|---|---|---|---|
| 增长性 | `revenue`, `netIncome` | 双折线图 | ⚠️ 有数据但不是真实财务数据 |
| 盈利能力 | `roe` | 单折线图 | ❌ 无数据，空白 |
| 财务健康 | `debtToEquity` | 单折线图 | ❌ 无数据，空白 |

**根因**: 数据来源是 `aggregateHistoryByYear(history)`，只使用 OHLCV 价格数据，无法产出真实财务指标。

---

### 4.4 ValuationPanel 内在价值估算

**文件**: `frontend/src/components/analysis/valuation-panel.tsx`

**Props**: `{ currentPrice: number, valuations: ValuationResult[] }`

**展示内容**:
1. 横向柱状图 — 各估值方法的内在价值 vs 当前股价（红色参考线）
2. 综合判断 Badge — 低估/高估/合理
3. 各方法安全边际列表

**⚠️ 已知 Bug — null 安全性问题**:

```typescript
// margin_of_safety 在后端可以为 null（如 DCF FCF<=0 时）
// 但前端直接当 number 使用：
<span className={v.margin_of_safety >= 0 ? "text-green-600" : "text-red-600"}>
  安全边际: {v.margin_of_safety.toFixed(1)}%    // ← null.toFixed(1) 会崩溃
</span>
```

同时前端 TypeScript 接口定义 `margin_of_safety: number` 与后端 `margin_of_safety: float | None` 不匹配。

---

### 4.5 MoatRadar 护城河雷达

**文件**: `frontend/src/components/analysis/moat-radar.tsx`

**Props**: `{ data: Array<{ subject: string; score: number }> }`

**数据映射**:
```typescript
data={report.scores.dimensions.map((d: any) => ({
  subject: d.label,   // "业务质量", "财务健康", "管理层质量", "估值水平"
  score: d.score,      // 0-100
}))}
```

使用 recharts `RadarChart` 渲染四维评分雷达图。当前实现为四维评分的可视化，标题"护城河分析"与实际数据（四维评分）有语义偏差 — 严格意义上护城河分析应该是独立的分析维度。

---

### 4.6 ScoreCard 与 RiskFactors

**ScoreCard**: 展示综合评分、评级和各维度得分明细。  
**RiskFactors**: 展示 5 项风险检查结果，区分已触发和未触发。

---

## 5. 后端返回的完整报告结构

```jsonc
{
  "id": "uuid",
  "ticker": "AAPL",
  "company_name": "Apple Inc.",
  "quote": {
    "ticker": "AAPL",
    "name": "Apple Inc.",
    "price": 178.72,
    "market_cap": 2800000000000,
    "pe_ratio": 29.5,
    "pb_ratio": 45.2,
    "dividend_yield": 0.005,
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "currency": "USD",
    "exchange": "NMS"
  },
  "scores": {
    "ticker": "AAPL",
    "company_name": "Apple Inc.",
    "overall_score": 58.3,
    "overall_level": "average",
    "dimensions": [
      {
        "dimension": "business_quality",
        "label": "业务质量",
        "weight": 0.3,
        "score": 85.2,
        "level": "excellent",
        "criteria": [
          { "name": "consistent_roe", "label": "ROE", "score": 100, "value": 156.0, "threshold": 15.0, "explanation": "ROE: 156.0%" },
          { "name": "profit_margins", "label": "净利润率", "score": 100, "value": 25.3, "threshold": 20.0, "explanation": "净利润率: 25.3%" },
          { "name": "revenue_growth", "label": "收入增长", "score": 21.0, "value": 0.021, "explanation": "收入增长: 2.1%" }
        ]
      },
      // ... financial_health, management_quality, valuation
    ],
    "strengths": ["业务质量: 85/100"],
    "weaknesses": ["管理层质量: 50/100", "估值水平: 42/100"]
  },
  "valuation": {
    "ticker": "AAPL",
    "company_name": "Apple Inc.",
    "current_price": 178.72,
    "valuations": [
      {
        "method": "dcf",
        "label": "DCF 现金流折现",
        "intrinsic_value_per_share": 145.32,  // 或 0 (FCF<=0 时)
        "current_price": 178.72,
        "margin_of_safety": -23.0,            // 或 null
        "verdict": "overvalued",              // 或 "n/a"
        "details": { "growth_rate": 0.08, "discount_rate": 0.10, ... }
      },
      {
        "method": "pe_relative",
        "label": "PE 相对估值",
        "intrinsic_value_per_share": 136.35,
        "current_price": 178.72,
        "margin_of_safety": -31.1,
        "verdict": "overvalued",
        "details": { "current_pe": 29.5, "fair_pe": 22.5, "eps": 6.06 }
      }
    ],
    "average_intrinsic_value": 140.84,
    "average_margin_of_safety": -26.9,
    "overall_verdict": "overvalued"
  },
  "risks": [
    { "id": "excessive_debt", "label": "高负债", "severity": "high", "description": "...", "triggered": true },
    { "id": "negative_fcf", "label": "负自由现金流", "severity": "critical", "description": "...", "triggered": false },
    // ... 共 5 项
  ],
  "ai_analysis": "## 总体评价\n\n从巴菲特和芒格的视角来看...",  // Markdown 文本
  "created_at": "2026-03-02T10:30:00"
}
```

---

## 6. 已知问题与根因分析

### 6.1 问题一：巴菲特芒格视角不显示

**现象**: AIAnalysis 组件区域显示占位文案"AI 分析正在生成中，或者暂时不可用"，或显示英文错误信息。

**可能根因排查路径**:

| 序号 | 可能原因 | 如何验证 | 严重度 |
|---|---|---|---|
| 1 | LLM API 配置错误 | 检查 `settings.openai_api_key`, `openai_model`, `openai_base_url` 是否正确 | 高 |
| 2 | LLM 调用抛异常 | 查看后端日志中的 `[analyze] LLM call failed` 异常堆栈 | 高 |
| 3 | LLM 返回空字符串 | 某些模型/配置下可能返回空 content | 中 |
| 4 | `ai_analysis` 包含错误文案 | 后端捕获异常后写入英文错误提示，前端原样渲染 | 中 |
| 5 | Prompt 组装失败 | `investment-criteria.json` 路径依赖 CWD，可能找不到文件 | 低 |
| 6 | 网络/超时 | LLM API 调用超时，被 except 捕获 | 中 |

**关键调试点**:

```python
# analysis_service.py 第 111-122 行
try:
    ai_response = await self.llm.chat(system_prompt=system_prompt, user_message=...)
    logger.info("[analyze] LLM response len=%d", len(ai_response.content))
except Exception as e:
    logger.exception("[analyze] LLM call failed")
    ai_response = LLMResponse(
        content=f"AI analysis temporarily unavailable (Error: {e})..."
    )
```

如果日志中出现 `LLM call failed`，则问题在 LLM 配置/连接层面。如果 `LLM response len=0`，则 LLM 返回了空内容。

---

### 6.2 问题二：内在价值数据错误

**现象**: ValuationPanel 显示的内在价值与实际不符，或页面直接崩溃。

**根因分析**:

#### 6.2.1 前端 null 安全性崩溃

```typescript
// valuation-panel.tsx 第 66-67 行
v.margin_of_safety >= 0        // null >= 0 → false (不崩)
v.margin_of_safety.toFixed(1)   // null.toFixed(1) → TypeError ❌ 崩溃
```

当 DCF 因 FCF ≤ 0 返回 `margin_of_safety: null` 时，前端调用 `.toFixed(1)` 导致运行时错误。

#### 6.2.2 DCF 股数推算不准确

```python
shares = quote.market_cap / quote.price  # 用市值/股价推算股数
```

- `market_cap` 来自 yfinance `info.marketCap`（可能延迟/不准确）
- `price` 来自 `info.currentPrice`（实时价格）
- 两者时间点可能不一致，导致计算的股数有偏差
- 建议使用 `info.get("sharesOutstanding")` 获取官方股数

#### 6.2.3 PE 估值参数硬编码

```python
historical_avg_pe=20.0,   # 对所有公司/行业使用相同值
industry_avg_pe=25.0,     # 不区分行业
```

对于高 PE 的成长股（如 PE=80 的科技股），使用 22.5 的公允 PE 会导致估值严重偏低。对于低 PE 的价值股（如 PE=8 的银行），会导致估值偏高。

#### 6.2.4 FCF 数据可能为 Mock

当 yfinance 获取失败时，`free_cash_flow` 回退到 Mock 值 50,000,000,000（500 亿），与真实值差距巨大。

#### 6.2.5 DCF 增长率/折现率为固定默认值

```python
DCFInput(
    free_cash_flow=metrics.free_cash_flow or 0,
    shares_outstanding=shares,
    # 以下全部使用 DCFInput 的默认值:
    # growth_rate=0.08, terminal_growth_rate=0.03, discount_rate=0.10
)
```

所有公司使用相同的增长率和折现率，未根据公司特征调整。

---

### 6.3 问题三：财务趋势只有增长性显示

**现象**: 财务趋势图的"增长性"Tab 有数据（但数据不正确），"盈利能力"和"财务健康"Tab 空白。

**根因**:

这是**数据源层面的根本性缺陷**，问题出在前端 `analysis/page.tsx` 的数据获取与转换逻辑：

```
实际数据流:
  financialAPI.getHistory("AAPL")
    → GET /api/financial/history/AAPL?period=10y
    → DataService.get_history()
    → 返回 OHLCV 价格数据 [{ date, open, high, low, close, volume }]
    → aggregateHistoryByYear()
    → 仅产出 { date, revenue: close×volume, netIncome: close }
    → FinancialChart 接收到的 data 不含 roe 和 debtToEquity
    → 盈利能力 Tab (依赖 roe) → 空
    → 财务健康 Tab (依赖 debtToEquity) → 空
```

**具体问题拆解**:

| 问题 | 详细说明 |
|---|---|
| **数据源错误** | `getHistory` 只返回股价/成交量（OHLCV），不包含财务报表数据 |
| **伪造财务数据** | `revenue = avgClose × avgVolume`（交易额，非公司收入）；`netIncome = avgClose`（股价，非净利润） |
| **缺失字段** | `aggregateHistoryByYear` 不产出 `roe`、`debtToEquity` 字段 |
| **未使用正确 API** | 后端有 `GET /api/financial/financials/{ticker}` 可返回真实财报数据，但前端从未调用 |
| **后端也缺历史趋势** | `DataService.get_key_metrics()` 只返回最新一期的快照，无多年历史序列 |

**应该的数据流**:

```
正确方案:
  financialAPI.getFinancials("AAPL")
    → GET /api/financial/financials/AAPL
    → DataService.get_financials()
    → 返回多年 income_statement, balance_sheet, cash_flow
    → 前端从中提取:
        revenue (Total Revenue by year)
        netIncome (Net Income by year)
        roe (Net Income / Equity by year)
        debtToEquity (Total Debt / Equity by year)
    → FinancialChart 三个 Tab 均有数据
```

---

## 7. 优化方向与建议

### 7.1 数据准确性优化

#### 7.1.1 财务趋势数据 — 最高优先级

| 任务 | 说明 |
|---|---|
| 后端新增历史指标接口 | 在 `DataService` 增加 `get_historical_metrics(ticker)` 方法，从 `stock.income_stmt` / `stock.balance_sheet` / `stock.cashflow` 提取多年数据，计算每年的 revenue, netIncome, roe, debtToEquity 等 |
| 前端调用正确 API | 使用 `/api/financial/financials/{ticker}` 获取真实财报，替代 `getHistory` 的 OHLCV 数据 |
| 移除 `aggregateHistoryByYear` | 该函数产出的"伪财务数据"应完全废弃 |

#### 7.1.2 Mock 数据标识

| 任务 | 说明 |
|---|---|
| 在 CompanyQuote/FinancialMetrics 中添加 `is_mock: bool` 字段 | 让调用方知道是真实数据还是 Mock |
| 前端对 Mock 数据做醒目提示 | 如添加黄色警告横幅："当前使用模拟数据，实际结果可能不同" |

#### 7.1.3 股数数据

| 任务 | 说明 |
|---|---|
| 使用 `info.sharesOutstanding` | 替代 `market_cap / price` 推算，减少误差 |

### 7.2 分析正确性优化

#### 7.2.1 PE 估值动态化

| 任务 | 说明 |
|---|---|
| 历史 PE | 从 yfinance 历史数据计算 5 年或 10 年平均 PE |
| 行业 PE | 建立行业 PE 对照表，或从数据接口动态获取 |
| 差异化增长率 | 根据 `revenue_growth` 和 `earnings_growth` 动态设置 DCF 的 `growth_rate` |

#### 7.2.2 接入 Owner Earnings 估值

| 任务 | 说明 |
|---|---|
| 调用 `owner_earnings_valuation` | 已实现但未接入，需在 `analyze()` 中补充调用 |
| 获取所需数据 | 从 income_stmt 获取 net_income、depreciation，从 cashflow 获取 capex、working_capital_change |

#### 7.2.3 评分公式修正

| 任务 | 说明 |
|---|---|
| 收入增长评分 | 当前 `revenue_growth * 100 / 10 * 100` 语义模糊，建议改为 `min(100, (revenue_growth / target_growth) * 100)`，target_growth 取 0.10 |
| 管理层默认分 | 50 分的固定值对综合评分有恒定 10 分的影响，考虑降低管理层权重或标注"未评估" |

#### 7.2.4 护城河分析独立化

当前"护城河雷达"实际展示的是四维评分，建议：
- 新增独立的护城河分析模块（品牌、网络效应、成本优势、转换成本、监管壁垒）
- 可由 LLM 辅助生成护城河评估

### 7.3 架构健壮性优化

#### 7.3.1 前端防御性编程

| 任务 | 说明 |
|---|---|
| ValuationPanel null 处理 | `margin_of_safety?.toFixed(1) ?? 'N/A'` |
| TypeScript 接口对齐 | `margin_of_safety: number \| null` 与后端保持一致 |
| 各组件数据校验 | 添加数据存在性和有效性检查 |

#### 7.3.2 后端路径与配置

| 任务 | 说明 |
|---|---|
| 统一文件路径 | `investment-criteria.json` 改用 `settings.knowledge_base_path` 拼接 |
| 使用 logging 替代 print | `data_service.py` 中的错误输出改为标准 logging |
| get_session 用法优化 | 改为 `async with` 上下文管理器 |

#### 7.3.3 LLM 失败体验优化

| 任务 | 说明 |
|---|---|
| 区分失败类型 | 配置错误 vs 网络超时 vs 内容为空 |
| 前端差异化展示 | 失败时显示具体原因和重试按钮，而非一刀切的占位文案 |
| 在 report 中添加 `ai_analysis_status` 字段 | `"success"` / `"failed"` / `"empty"` |

---

## 附录 A：文件依赖关系图

```
analysis.py (API)
    └── AnalysisService
            ├── DataService
            │     └── yfinance (外部)
            ├── CompanyScorer
            │     └── CompanyQuote + FinancialMetrics (dataclass)
            ├── ValuationEngine
            │     └── DCFInput + ValuationResult + ValuationSummary (Pydantic)
            ├── RiskChecker
            │     └── RiskFactor (Pydantic)
            ├── PromptEngine
            │     └── PromptLoader
            │           └── prompts/ (MD 文件)
            ├── LLMClient
            │     └── OpenAI API (外部)
            └── AnalysisReportDB
                  └── SQLite (database.py)
```

## 附录 B：Prompt 模板文件清单

| 文件 | 类型 | 用途 |
|---|---|---|
| `prompts/system-base.md` | 系统基础 | 定义 AI 助手身份与核心原则 |
| `prompts/personas/analyst.md` | 人格 | 金融分析师角色（数据驱动、四维分析） |
| `prompts/personas/buffett.md` | 人格 | 巴菲特角色（用于聊天模式） |
| `prompts/personas/munger.md` | 人格 | 芒格角色（用于聊天模式） |
| `prompts/personas/teacher.md` | 人格 | 教师角色（用于学习模式） |
| `prompts/tasks/company-analysis.md` | 任务 | 公司分析输出结构模板 |
| `prompts/tasks/investment-advice.md` | 任务 | 投资建议任务 |
| `prompts/tasks/concept-explain.md` | 任务 | 概念解释任务 |
| `prompts/tasks/case-study.md` | 任务 | 案例分析任务 |

## 附录 C：关键 Pydantic 模型

```python
class AnalysisRequest(BaseModel):
    ticker: str
    manual_data: dict | None = None

class DCFInput(BaseModel):
    free_cash_flow: float
    growth_rate: float = 0.08
    terminal_growth_rate: float = 0.03
    discount_rate: float = 0.10
    high_growth_years: int = 10
    shares_outstanding: float = 1

class ValuationResult(BaseModel):
    method: str
    label: str
    intrinsic_value_per_share: float | None
    current_price: float
    margin_of_safety: float | None     # ← 可为 null
    verdict: str                        # "undervalued" | "fairly_valued" | "overvalued" | "n/a"
    details: dict = {}

class ValuationSummary(BaseModel):
    ticker: str
    company_name: str
    current_price: float
    valuations: list[ValuationResult]
    average_intrinsic_value: float | None
    average_margin_of_safety: float | None
    overall_verdict: str

class OverallScore(BaseModel):
    ticker: str
    company_name: str
    overall_score: float               # 0-100 加权综合分
    overall_level: ScoreLevel
    dimensions: list[DimensionResult]
    strengths: list[str] = []
    weaknesses: list[str] = []

class RiskFactor(BaseModel):
    id: str
    label: str
    severity: str                       # "critical" | "high" | "medium" | "low"
    description: str
    triggered: bool
```

---

## 附录 D：优化变更日志 (2026-03-02)

### 已完成的优化

#### 1. 财务趋势图 — 数据源彻底修复

**问题**: 前端使用 OHLCV 股价数据伪装成财务数据，盈利能力和财务健康 Tab 空白。

**修复**:
- 后端新增 `DataService.get_historical_metrics()` 方法：从 yfinance 的 `income_stmt`、`balance_sheet`、`cashflow` 三张报表中按年提取真实财务指标（revenue, netIncome, roe, debtToEquity, netMargin, grossMargin, freeCashFlow）
- 后端新增 `GET /api/financial/historical-metrics/{ticker}` API 端点
- 前端 `api.ts` 新增 `financialAPI.getHistoricalMetrics()` 调用
- 前端 `page.tsx` 移除虚假的 `aggregateHistoryByYear()` 函数，改用真实财报数据
- 前端 `financial-chart.tsx` 增加数字格式化（亿/万亿），增加盈利能力 Tab 展示净利率，增加空数据友好提示

#### 2. 内在价值估算 — 数据准确性修复

**问题**: `margin_of_safety` 为 null 时前端崩溃、DCF 股数不准、PE 参数硬编码。

**修复**:
- 前端 `valuation-panel.tsx`：`margin_of_safety` 接口类型改为 `number | null`，渲染时 null 安全处理，过滤无效估值结果
- 后端使用 `quote.shares_outstanding`（yfinance 官方股数），无数据时回退到 `market_cap / price`
- 后端 PE 相对估值：使用 `forward_pe` 与 `trailing_pe` 的加权混合作为历史参考，替代硬编码 20
- DCF 增长率动态化：基于公司实际 `revenue_growth` 或 `earnings_growth`，限制在 2%-20% 范围内
- 新增 Owner Earnings（股东盈余法）估值接入，从财报提取 net_income、depreciation、capex、working_capital_change

#### 3. 巴菲特芒格视角 — 可靠性提升

**问题**: LLM 调用失败或路径问题导致 AI 分析不显示。

**修复**:
- `investment-criteria.json` 路径查找改为多候选路径策略（settings 路径 → 相对路径 → backend 前缀路径）
- LLM 调用提示语改为中文（"请对 ... 进行深度分析，请用中文回答"）
- `max_tokens` 从 2000 提升到 4000，防止分析内容被截断
- 新增 `ai_analysis_status` 字段（"success"/"empty"/"failed"），区分失败类型
- LLM 失败时返回中文错误信息（Markdown 格式），前端可正常渲染

#### 4. 评分公式修正

**问题**: 收入增长评分公式 `revenue_growth * 100 / 10 * 100` 语义模糊。

**修复**: 拆分为清晰的两步——先将小数转为百分比 `growth_pct = revenue_growth * 100`，再按目标值 10% 评分 `score = growth_pct / 10 * 100`。

#### 5. Mock 数据标识

**问题**: yfinance 获取失败时静默返回 Mock 数据，前端无法区分。

**修复**:
- `CompanyQuote` 和 `FinancialMetrics` 新增 `is_mock: bool` 字段
- 报告新增 `data_is_mock` 字段
- 前端显示黄色警告横幅："当前使用模拟数据"
- 分析日志中输出 Mock 数据警告
- 后端错误日志从 `print()` 迁移到 `logging` 模块

#### 6. 数据模型扩展

- `CompanyQuote` 新增: `shares_outstanding`, `forward_pe`, `is_mock`
- `FinancialMetrics` 新增: `net_income`, `depreciation`, `capex`, `working_capital_change`, `is_mock`
- 所有新字段均为可选（带默认值），向后兼容
