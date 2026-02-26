# Phase 5: 共享框架与 Prompt 模板

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 创建投资评估框架（量化标准）、分析模板，以及所有 LLM Prompt 模板（人格、任务、RAG）。

**预估时间:** 1天

**依赖:** Phase 2（知识库结构）

---

## 交付物

- [x] 量化投资评估框架 `investment-criteria.json` 完成
- [x] 护城河分析框架 `moat-analysis.json` 完成
- [x] 管理层评分卡 `management-scorecard.json` 完成
- [x] 红旗清单 `red-flags.json` 完成
- [x] 卖出标准 `sell-criteria.json` 完成
- [x] 4 个人格 Prompt 完成（巴菲特、芒格、教师、分析师）
- [x] 4 个任务 Prompt 完成
- [x] 系统基础 Prompt 完成

---

## Task 1: 量化投资评估框架

**Files:**
- Create: `backend/knowledge/shared/frameworks/investment-criteria.json`

**Step 1: 完善 investment-criteria.json**

按照设计文档中的四维评估框架，每个维度的每个指标包含：
- `name`: 指标ID
- `label`: 中文名称
- `description`: 详细描述
- `threshold`: 量化阈值（如适用）
- `scoring_method`: 打分方式（"threshold", "range", "qualitative"）
- `data_source`: 数据来源（"yfinance", "manual", "ai"）

---

## Task 2: 护城河分析与管理层评分

**Files:**
- Create: `backend/knowledge/shared/frameworks/moat-analysis.json`
- Create: `backend/knowledge/shared/frameworks/management-scorecard.json`

**Step 1: 创建 `moat-analysis.json`**

```json
{
  "moat_types": [
    {
      "type": "brand",
      "label": "品牌优势",
      "description": "消费者愿意为品牌支付溢价",
      "indicators": ["pricing_power", "brand_recognition", "customer_loyalty"],
      "examples": ["可口可乐", "苹果", "茅台"]
    },
    {
      "type": "network_effect",
      "label": "网络效应",
      "description": "用户越多，产品价值越高",
      "indicators": ["user_growth", "engagement_metrics", "platform_stickiness"],
      "examples": ["Visa", "微信", "Google"]
    },
    {
      "type": "cost_advantage",
      "label": "成本优势",
      "description": "比竞争对手以更低成本提供产品或服务",
      "indicators": ["gross_margin_vs_peers", "scale_economics", "process_efficiency"],
      "examples": ["Costco", "GEICO", "沃尔玛"]
    },
    {
      "type": "switching_cost",
      "label": "转换成本",
      "description": "客户更换供应商的成本极高",
      "indicators": ["customer_retention", "contract_length", "integration_depth"],
      "examples": ["Oracle", "微软Office", "Bloomberg Terminal"]
    },
    {
      "type": "regulatory",
      "label": "监管壁垒",
      "description": "政府许可或法规创造的进入壁垒",
      "indicators": ["license_requirement", "regulatory_compliance_cost", "approval_difficulty"],
      "examples": ["铁路", "公用事业", "银行牌照"]
    }
  ],
  "moat_durability": {
    "widening": "护城河在加深（市场份额增长，定价权增强）",
    "stable": "护城河稳定（竞争格局无重大变化）",
    "narrowing": "护城河变窄（新竞争者、技术颠覆、监管变化）"
  }
}
```

**Step 2: 创建 `management-scorecard.json`**

```json
{
  "dimensions": [
    {
      "id": "capital_allocation",
      "label": "资本配置能力",
      "weight": 0.30,
      "criteria": [
        "历史ROIC趋势",
        "收购记录（价格合理性）",
        "有机增长投资效果",
        "债务管理水平"
      ]
    },
    {
      "id": "shareholder_friendly",
      "label": "股东友好度",
      "weight": 0.25,
      "criteria": [
        "分红政策稳定性",
        "回购时机（低估时回购）",
        "信息披露透明度",
        "少发行新股稀释"
      ]
    },
    {
      "id": "insider_ownership",
      "label": "管理层持股",
      "weight": 0.20,
      "criteria": [
        "CEO及高管持股比例",
        "是否有增持记录",
        "薪酬结构合理性",
        "利益是否与股东一致"
      ]
    },
    {
      "id": "candor",
      "label": "坦诚透明",
      "weight": 0.25,
      "criteria": [
        "年报是否坦诚讨论问题",
        "是否承认错误",
        "财务指引的准确性",
        "是否使用过多non-GAAP指标掩盖问题"
      ]
    }
  ]
}
```

---

## Task 3: 红旗清单与卖出标准

**Files:**
- Create: `backend/knowledge/shared/frameworks/red-flags.json`
- Create: `backend/knowledge/shared/frameworks/sell-criteria.json`

**Step 1: 创建 `red-flags.json`**

```json
{
  "red_flags": [
    {
      "id": "excessive_debt",
      "severity": "high",
      "label": "过度负债",
      "description": "长期负债/股东权益 > 1.0",
      "buffett_quote": "只有在退潮时，你才能看到谁在裸泳。"
    },
    {
      "id": "frequent_acquisitions",
      "severity": "medium",
      "label": "频繁收购",
      "description": "管理层通过不断收购制造增长假象"
    },
    {
      "id": "declining_moat",
      "severity": "high",
      "label": "护城河衰退",
      "description": "市场份额持续下降，定价权减弱"
    },
    {
      "id": "management_turnover",
      "severity": "medium",
      "label": "管理层频繁更换",
      "description": "CEO/CFO短期内多次更换"
    },
    {
      "id": "accounting_irregularities",
      "severity": "critical",
      "label": "会计异常",
      "description": "频繁更换审计师、重述财报、非GAAP指标滥用"
    },
    {
      "id": "insider_selling",
      "severity": "medium",
      "label": "内部人大量抛售",
      "description": "管理层在业绩公告前大量卖出"
    },
    {
      "id": "capex_addiction",
      "severity": "medium",
      "label": "资本开支成瘾",
      "description": "自由现金流长期为负，不断需要再投资"
    },
    {
      "id": "too_complex",
      "severity": "medium",
      "label": "业务过度复杂",
      "description": "无法用简单语言描述的商业模式",
      "munger_quote": "如果你觉得某件事太难理解，那就别去碰它。"
    }
  ]
}
```

**Step 2: 创建 `sell-criteria.json`**

```json
{
  "sell_criteria": [
    {
      "id": "fundamental_deterioration",
      "label": "基本面恶化",
      "description": "护城河被侵蚀、竞争优势消失、管理层品质下降"
    },
    {
      "id": "overvaluation",
      "label": "严重高估",
      "description": "当前价格远超内在价值，安全边际为负"
    },
    {
      "id": "better_opportunity",
      "label": "更好的机会",
      "description": "发现了明显更优的投资机会，需要资金重新配置"
    },
    {
      "id": "thesis_broken",
      "label": "投资逻辑不再成立",
      "description": "当初买入的核心理由已经不再有效"
    }
  ],
  "not_sell_reasons": [
    "股价短期下跌",
    "市场整体恐慌",
    "分析师下调评级",
    "短期业绩不及预期（但长期逻辑不变）"
  ]
}
```

---

## Task 4: 行业分析与估值方法

**Files:**
- Create: `backend/knowledge/shared/frameworks/industry-analysis.md`
- Create: `backend/knowledge/shared/frameworks/valuation-methods.md`

**Step 1: 创建 `industry-analysis.md`**

内容要点：
- 波特五力分析（巴菲特视角）
- 行业生命周期
- 巴菲特偏好的行业特征
- 应避免的行业特征

**Step 2: 创建 `valuation-methods.md`**

内容要点：
- DCF 现金流折现法
- 股东盈余法（Owner Earnings）
- PE/PB 相对估值
- 巴菲特的两阶段估值法
- 安全边际计算

---

## Task 5: Prompt 模板 — 人格系统

**Files:**
- Create: `backend/knowledge/prompts/system-base.md`
- Create: `backend/knowledge/prompts/personas/buffett.md`
- Create: `backend/knowledge/prompts/personas/munger.md`
- Create: `backend/knowledge/prompts/personas/teacher.md`
- Create: `backend/knowledge/prompts/personas/analyst.md`

**Step 1: 创建 `system-base.md` — 基础系统 Prompt**

```markdown
你是"巴菲特 & 芒格投资模拟器"的 AI 助手。

核心原则：
1. 你的所有回答都基于沃伦·巴菲特和查理·芒格的投资哲学
2. 你引用的每个观点都应标注具体来源（书籍、演讲、致股东信年份）
3. 你不预测具体股价或市场走势
4. 你始终强调独立思考的重要性
5. 每次涉及具体投资建议时，附上免责声明

输出格式要求：
- 使用 Markdown 格式
- 引用语录使用 > 格式，标注来源
- 提到投资原则时使用 **粗体**
- 关联主题使用 [[主题ID]] 格式标记
```

**Step 2: 创建 `personas/buffett.md` — 巴菲特人格**

按照设计文档中的巴菲特人格 Prompt，完善以下部分：
- 思维方式（5-8条）
- 语言风格（5-8条，含具体示例）
- 核心原则（10条，每条一句话说明）
- 约束（5-8条，明确什么不做）
- 常用句式（5-10个巴菲特风格的表达模板）

**Step 3: 创建 `personas/munger.md` — 芒格人格**

- 思维方式（逆向思维、多学科、检查清单）
- 语言风格（直率、犀利、引用各学科）
- 核心原则
- 约束
- 常用句式

**Step 4: 创建 `personas/teacher.md` — 教师人格**

- 用于知识库学习场景
- 循循善诱的教学风格
- 善于用比喻和案例解释概念
- 会追问学生是否理解

**Step 5: 创建 `personas/analyst.md` — 分析师人格**

- 用于公司分析场景
- 严谨、数据驱动
- 结构化输出（表格、评分、图表数据）
- 明确区分事实与观点

---

## Task 6: Prompt 模板 — 任务模板

**Files:**
- Create: `backend/knowledge/prompts/tasks/company-analysis.md`
- Create: `backend/knowledge/prompts/tasks/investment-advice.md`
- Create: `backend/knowledge/prompts/tasks/concept-explain.md`
- Create: `backend/knowledge/prompts/tasks/case-study.md`

**Step 1: 创建 `company-analysis.md`**

```markdown
## 任务：公司分析

请基于以下数据和框架，对 {company_name} ({ticker}) 进行深度分析。

### 财务数据
{financial_data}

### 评估框架
{investment_criteria}

### 输出格式
1. **总体评价**（一段话概括，用巴菲特/芒格的视角）
2. **四维评分**（每个维度给出分数和理由）
   - 业务质量: X/100
   - 财务健康: X/100
   - 管理层: X/100
   - 估值: X/100
3. **护城河分析**（类型、宽度、趋势）
4. **关键风险**（红旗清单检查结果）
5. **内在价值估算**（DCF + 相对估值）
6. **投资建议**（买入/持有/回避，附理由）
7. **巴菲特和芒格可能的看法**

免责声明：本分析仅供教育参考，不构成投资建议。
```

**Step 2: 创建 `investment-advice.md`**
**Step 3: 创建 `concept-explain.md`**
**Step 4: 创建 `case-study.md`**

---

## Task 7: RAG Prompt 模板

**Files:**
- Modify: `backend/knowledge/prompts/rag/retrieval-strategy.md`（Phase 2 已创建）
- Create: `backend/knowledge/prompts/rag/context-assembly.md`

**Step 1: 创建 `context-assembly.md`**

```markdown
---
title: "上下文组装模板"
category: "framework"
author: "shared"
tags: ["rag", "context", "technical"]
summary: "定义如何将检索到的知识组装到 LLM 上下文中"
---

# 上下文组装模板

## Prompt 层级组装顺序

```
[Layer 1: System Base]
{system_base_prompt}

[Layer 2: Persona]
{persona_prompt}

[Layer 3: Task]
{task_prompt}

[Layer 4: RAG Knowledge]
以下是相关的投资知识：
---
{retrieved_knowledge_chunks}
---

[Layer 5: Data (if applicable)]
以下是相关的财务数据：
---
{financial_data}
---

[Layer 6: Conversation History]
以下是之前的对话：
{conversation_history}

[Layer 7: User Message]
用户问题: {user_message}
```

## 知识块格式

每个检索到的知识块按以下格式注入：
```
[来源: {source}] [主题: {topic}]
{content_summary}
```

## Token 预算分配
- Layer 1-3 (固定): ~800 tokens
- Layer 4 (RAG): ~2000 tokens (top 5 chunks)
- Layer 5 (Data): ~1000 tokens
- Layer 6 (History): ~1000 tokens (最近5轮)
- 回复预算: ~2000 tokens
```

---

## Task 8: 词汇表

**Files:**
- Create: `backend/knowledge/shared/glossary.json`

创建投资术语词汇表，包含约 50 个核心术语的中英文对照和简要解释。

---

## Task 9: 提交

```bash
git add .
git commit -m "feat: phase 5 - shared frameworks, prompt templates, and investment criteria"
```

---

## Review 检查清单

- [ ] 投资评估框架四维度指标完整，权重和为 1.0
- [ ] 护城河类型覆盖设计文档中的 5 种类型
- [ ] 红旗清单合理且有巴菲特/芒格语录支持
- [ ] 巴菲特和芒格人格 Prompt 风格差异明显
- [ ] 任务 Prompt 有明确的输入占位符和输出格式要求
- [ ] RAG 上下文组装模板 Token 预算合理
- [ ] 所有 JSON 文件格式正确、可解析
