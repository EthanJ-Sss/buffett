# 巴菲特 & 查理·芒格投资模拟器 — 设计文档

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个基于 LLM 的巴菲特&芒格投资模拟器 Web 应用，提供投资理论深度学习、投资建议对话、公司分析三大核心功能。

**Architecture:** FastAPI (Python) 后端 + Next.js (TypeScript) 前端，前后端分离架构。后端集成 OpenAI GPT API、ChromaDB 向量检索、yfinance 财务数据；前端使用 shadcn/ui + Recharts 提供现代化交互体验。

**Tech Stack:** Python 3.12, FastAPI, OpenAI SDK, ChromaDB, yfinance, pandas, SQLite | Next.js 14, TypeScript, Tailwind CSS, shadcn/ui, Recharts

---

## 一、系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Next.js Frontend                      │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ 投资理论  │  │  投资建议对话  │  │   公司分析仪表盘   │  │
│  │ 知识库浏览 │  │  (Chat UI)   │  │  (Dashboard)      │  │
│  └──────────┘  └──────────────┘  └───────────────────┘  │
└───────────────────────┬─────────────────────────────────┘
                        │ REST API / WebSocket (SSE)
┌───────────────────────┴─────────────────────────────────┐
│                   FastAPI Backend                         │
│  ┌─────────────┐  ┌────────────┐  ┌──────────────────┐  │
│  │ Knowledge    │  │ Advisor    │  │ Company Analyzer │  │
│  │ Engine       │  │ Engine     │  │ Engine           │  │
│  └──────┬──────┘  └─────┬──────┘  └────────┬─────────┘  │
│         │               │                   │            │
│  ┌──────┴───────────────┴───────────────────┴─────────┐  │
│  │              Core: Prompt Engine                     │  │
│  │  (System Prompts + 知识库 RAG + 思维框架)            │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │                                 │
│  ┌──────────────┐  ┌────┴──────┐  ┌────────────────────┐ │
│  │ 知识库(MD/JSON)│ │ OpenAI API│  │ 财务数据 API       │ │
│  │ + ChromaDB    │ │           │  │ (Yahoo Finance等)  │ │
│  └──────────────┘  └───────────┘  └────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

---

## 二、深度投资知识库

### 知识来源全景

#### 巴菲特 (Warren Buffett)

**书籍与传记：**
- 《滚雪球》(The Snowball) — Alice Schroeder
- 《巴菲特致股东的信》(The Essays of Warren Buffett) — Lawrence Cunningham 编
- 《巴菲特之道》(The Warren Buffett Way) — Robert Hagstrom
- 《巴菲特的护城河》(The Little Book That Builds Wealth) — Pat Dorsey
- 《跳着踢踏舞去上班》(Tap Dancing to Work) — Carol Loomis

**伯克希尔年度致股东信 (1965-2025，60年)：**
- 每封信提取：核心主题、投资决策、市场观点、经典语录

**公开演讲与访谈：**
- 伯克希尔年度股东大会 Q&A (1994-2025)
- 佛罗里达大学演讲 (1998)
- 乔治亚理工学院演讲
- CNBC/Bloomberg 经典访谈
- HBO 纪录片《成为沃伦·巴菲特》

**经典投资案例（完整复盘）：**
- 早期：GEICO, American Express, 华盛顿邮报
- 中期：可口可乐, 吉列, Wells Fargo
- 近期：苹果, 日本商社, Occidental Petroleum
- 失败案例：Dexter Shoe, Tesco, Kraft Heinz

#### 查理·芒格 (Charlie Munger)

**书籍：**
- 《穷查理宝典》(Poor Charlie's Almanack)
- 《查理·芒格的原则》(Tao of Charlie Munger)
- 《探索智慧：从达尔文到芒格》(Seeking Wisdom) — Peter Bevelin

**经典演讲：**
- 哈佛大学毕业典礼演讲 "如何让自己的生活悲惨"
- 人类误判心理学 (The Psychology of Human Misjudgment)
- USC 商学院演讲 "论基本的、普世的智慧"
- Daily Journal 年度股东会 Q&A
- Wesco Financial 年度股东会

**思维模型体系 (100+个模型)：**
- 数学：复利、排列组合、贝叶斯
- 心理学：25种人类误判倾向
- 经济学：规模优势、竞争毁灭
- 生物学：进化论、红皇后效应
- 物理学：临界质量、均值回归
- 工程学：冗余备份、断裂点

### 知识库文件结构

```
knowledge/
├── sources/
│   ├── books.json
│   ├── speeches.json
│   └── cases.json
│
├── buffett/
│   ├── philosophy/
│   │   ├── evolution.md
│   │   ├── core-principles.md
│   │   ├── circle-of-competence.md
│   │   ├── mr-market.md
│   │   ├── margin-of-safety.md
│   │   ├── moat-theory.md
│   │   ├── intrinsic-value.md
│   │   ├── owner-earnings.md
│   │   └── temperament.md
│   ├── letters/
│   │   ├── 1960s/ ... 2020s/
│   │   ├── index.json
│   │   └── key-quotes.json
│   ├── interviews/
│   │   ├── annual-meetings/
│   │   ├── university-talks/
│   │   └── media-interviews/
│   └── cases/
│       ├── template.md
│       ├── successes/
│       │   ├── coca-cola.md
│       │   ├── apple.md
│       │   ├── geico.md
│       │   ├── american-express.md
│       │   ├── washington-post.md
│       │   ├── sees-candies.md
│       │   ├── bnsf-railway.md
│       │   └── ...
│       └── failures/
│           ├── dexter-shoe.md
│           ├── tesco.md
│           ├── kraft-heinz.md
│           ├── berkshire-textile.md
│           └── ...
│
├── munger/
│   ├── philosophy/
│   │   ├── worldly-wisdom.md
│   │   ├── inversion.md
│   │   ├── checklist-method.md
│   │   ├── lollapalooza-effect.md
│   │   └── multidisciplinary.md
│   ├── mental-models/
│   │   ├── index.json
│   │   ├── mathematics/
│   │   ├── psychology/
│   │   │   ├── 25-cognitive-biases.md
│   │   │   ├── incentive-effects.md
│   │   │   ├── social-proof.md
│   │   │   └── ...
│   │   ├── economics/
│   │   ├── biology/
│   │   ├── physics/
│   │   └── engineering/
│   ├── speeches/
│   │   ├── psychology-of-misjudgment.md
│   │   ├── usc-worldly-wisdom.md
│   │   ├── harvard-how-to-be-miserable.md
│   │   └── ...
│   └── cases/
│       ├── costco.md
│       ├── byd.md
│       ├── daily-journal.md
│       └── ...
│
├── shared/
│   ├── frameworks/
│   │   ├── investment-criteria.json
│   │   ├── moat-analysis.json
│   │   ├── management-scorecard.json
│   │   ├── red-flags.json
│   │   ├── industry-analysis.md
│   │   ├── valuation-methods.md
│   │   └── sell-criteria.json
│   ├── quotes/
│   │   ├── by-topic.json
│   │   └── by-source.json
│   └── glossary.json
│
└── prompts/
    ├── system-base.md
    ├── personas/
    │   ├── buffett.md
    │   ├── munger.md
    │   ├── teacher.md
    │   └── analyst.md
    ├── tasks/
    │   ├── company-analysis.md
    │   ├── investment-advice.md
    │   ├── concept-explain.md
    │   └── case-study.md
    └── rag/
        ├── retrieval-strategy.md
        └── context-assembly.md
```

### 知识库元数据标准

每个知识条目均包含统一的元数据头：

```markdown
---
title: "护城河理论"
category: "investment_philosophy"
author: "buffett"
sources: ["letters/1995", "books/the-warren-buffett-way/ch5"]
related: ["intrinsic-value", "competitive-advantage", "pricing-power"]
tags: ["moat", "competitive-advantage", "durable"]
summary: "企业的护城河是保护其长期盈利能力的持续竞争优势..."
---
```

### 知识库四层架构

| 层级 | 说明 | 用途 |
|------|------|------|
| **索引层** | `index.json`，记录所有知识条目的元数据、标签、关联 | 快速定位相关知识 |
| **摘要层** | 每个主题的精炼摘要（200-500字） | 注入 LLM 上下文窗口 |
| **详情层** | 完整的分析、引用原文、案例 | 深度学习时按需加载 |
| **语录层** | 原话引用，标注来源和年份 | 增强回答的权威性和可信度 |

### 量化投资评估框架 (investment-criteria.json)

```json
{
  "business_quality": {
    "weight": 0.30,
    "criteria": [
      {"name": "consistent_roe", "description": "过去10年ROE持续>15%", "threshold": 15},
      {"name": "profit_margins", "description": "净利润率稳定或上升"},
      {"name": "moat_type", "description": "护城河类型", "types": ["brand", "network_effect", "cost_advantage", "switching_cost", "regulatory"]},
      {"name": "simple_business", "description": "业务是否简单可理解"}
    ]
  },
  "financial_health": {
    "weight": 0.25,
    "criteria": [
      {"name": "debt_to_equity", "description": "长期负债/股东权益 < 0.5", "threshold": 0.5},
      {"name": "current_ratio", "description": "流动比率 > 1.5", "threshold": 1.5},
      {"name": "free_cash_flow", "description": "自由现金流持续为正"},
      {"name": "capex_ratio", "description": "资本支出/净利润 < 50%", "threshold": 50}
    ]
  },
  "management_quality": {
    "weight": 0.20,
    "criteria": [
      {"name": "capital_allocation", "description": "资本配置能力"},
      {"name": "shareholder_friendly", "description": "是否对股东友好（回购、分红）"},
      {"name": "insider_ownership", "description": "管理层持股比例"},
      {"name": "candor", "description": "管理层是否坦诚透明"}
    ]
  },
  "valuation": {
    "weight": 0.25,
    "criteria": [
      {"name": "pe_ratio", "description": "PE相对历史和行业水平"},
      {"name": "intrinsic_value", "description": "DCF内在价值估算"},
      {"name": "margin_of_safety", "description": "当前价格vs内在价值的安全边际 > 25%", "threshold": 25},
      {"name": "owner_earnings_yield", "description": "股东盈余收益率"}
    ]
  }
}
```

---

## 三、功能模块一：投资理论学习中心

### 页面布局

```
┌─────────────────────────────────────────────────────────────┐
│  📖 投资理论学习中心                              🔍 搜索    │
├─────────────┬───────────────────────────────────────────────┤
│  导航目录    │   内容展示区                                   │
│             │   ┌─────────────────────────────────────────┐ │
│  ▼ 巴菲特    │   │  主题内容（概念解读 + 原则 + 案例）     │ │
│  ▼ 芒格      │   │  经典语录引用（带来源标注）              │ │
│  ▼ 投资框架  │   │  关联主题推荐                           │ │
│  ▼ 经典案例  │   └─────────────────────────────────────────┘ │
│             │   ┌─────────────────────────────────────────┐ │
│             │   │  💬 向巴菲特/芒格提问（AI 问答区）       │ │
│             │   └─────────────────────────────────────────┘ │
└─────────────┴───────────────────────────────────────────────┘
```

### 核心功能清单

| 功能 | 说明 |
|------|------|
| **主题浏览** | 按主题层级浏览全部投资理论，支持全文搜索 |
| **关联导航** | 每个概念自动关联相关概念、案例、语录 |
| **时间线视图** | 按年份浏览致股东信，看思想如何演变 |
| **案例学习** | 每个投资案例包含：背景、买入逻辑、持有过程、结果、启示 |
| **语录库** | 可按主题/来源浏览，标注原始出处 |
| **AI 问答** | 任何页面底部都可向"巴菲特/芒格"提问，AI 基于知识库回答 |
| **思维模型图谱** | 芒格的 100+ 思维模型可视化展示，展示模型间的关联 |

---

## 四、功能模块二：投资建议对话

### 页面设计

```
┌─────────────────────────────────────────────────────────────┐
│  💬 投资建议对话                [巴菲特模式 ▼] [芒格模式]    │
├─────────────────────────────────────────────────────────────┤
│  对话消息区（流式输出）                                       │
│  每条 AI 回复附带：引用原则链接 + 参考案例链接               │
│                                                             │
│  ┌──────────────────────────────────────────────────┐       │
│  │ 输入你的问题或想法...                            │ 发送  │
│  └──────────────────────────────────────────────────┘       │
│  快捷话题: [我该如何开始投资？] [如何评估一家公司？]          │
│           [当前市场环境分析] [帮我检查投资组合]                │
└─────────────────────────────────────────────────────────────┘
```

### 对话引擎流程

```
用户输入 → 意图识别 → 知识检索(RAG/ChromaDB) → 上下文组装 → OpenAI API → 后处理(提取引用) → 展示
```

### 两种人格模式

| 模式 | 人格 | 风格 |
|------|------|------|
| **巴菲特模式** | 友善、幽默、善用比喻，强调长期持有，喜欢用生意人思维 | "如果你不愿意持有一只股票十年，那就十分钟也不要持有" |
| **芒格模式** | 直率、犀利、多学科思维，善用逆向思维和心理学分析 | "反过来想，总是反过来想。" |

### 建议输出结构

每次投资建议都包含：
1. **核心建议** — 明确的方向性判断
2. **理论依据** — 引用具体的投资原则（可点击跳转到知识库）
3. **历史案例** — 类似情况下巴菲特/芒格的做法
4. **风险提醒** — 基于安全边际原则的风险提示
5. **思考提问** — 反问用户几个关键问题，促进独立思考
6. **免责声明** — 这是教育性的模拟，不构成真实投资建议

---

## 五、功能模块三：公司分析仪表盘

### 页面布局

```
┌─────────────────────────────────────────────────────────────┐
│  📊 公司分析    🔍 [输入公司名称或代码]              分析    │
├─────────────────────────────────────────────────────────────┤
│  ┌─ 公司概览 ──── 巴菲特-芒格评分: XX/100 ──────────────┐  │
│  │  当前价格 │ 市值 │ 行业 │ PE │ ROE                    │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─ 四维评估 ──────────────────────────────────────────┐   │
│  │  🟢 业务质量    ████████████░░  85/100              │   │
│  │  🟢 财务健康    █████████████░  90/100              │   │
│  │  🟡 管理层质量  ████████░░░░░  72/100              │   │
│  │  🟡 估值水平    ████████░░░░░  70/100              │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─ AI 定性分析 ─ "巴菲特会怎么看？" ─────────────────┐    │
│  │  基于知识库 + 财务数据的深度分析文字                  │    │
│  └────────────────────────────────────────────────────┘    │
│                                                             │
│  ┌─ 护城河 ─┐ ┌─ 财务数据 ─┐ ┌─ 内在价值 ─┐              │
│  │ 雷达图    │ │ 10年趋势图  │ │ DCF估值区间 │              │
│  └──────────┘ └────────────┘ └────────────┘              │
│                                                             │
│  ┌─ 管理层评估 ──┐  ┌─ 风险因素 ────────────────────┐     │
│  │ 各维度评级     │  │ 红/黄/绿 风险清单             │     │
│  └───────────────┘  └──────────────────────────────┘     │
│                                                             │
│  ┌─ 💬 AI 深度对话 ──────────────────────────────────┐    │
│  │ 可就此公司继续向 AI 提问                           │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### 分析流程

```
用户输入公司名称/代码
    │
    ▼
┌─────────────────────┐
│ 1. 数据采集          │  Yahoo Finance → 价格/市值/财务报表
│    + 手动输入补充     │  用户可修正或补充数据
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ 2. 量化评估          │  基于 investment-criteria.json 计算各维度得分
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ 3. 内在价值计算       │  DCF模型 + 股东盈余法 + PE/PB相对估值
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ 4. AI 定性分析       │  Prompt组装(分析师人格+数据+知识库) → OpenAI
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ 5. 报告生成          │  综合评分+护城河+财务+管理层+估值+风险+建议
└─────────────────────┘
```

### 四维分析框架

| 维度 | 关键指标 | 判断标准 |
|------|---------|---------|
| **业务质量** (30%) | ROE、净利率、收入增长、护城河类型 | ROE > 15% 持续10年，业务简单可理解 |
| **财务健康** (25%) | 负债率、流动比率、FCF、资本开支比 | 长期负债/权益 < 0.5，FCF持续为正 |
| **管理层** (20%) | 资本配置、回购/分红、持股、坦诚度 | 是否为股东创造价值，是否诚实坦诚 |
| **估值** (25%) | PE、PB、DCF内在价值、安全边际 | 安全边际 > 25%，价格低于内在价值 |

---

## 六、技术栈

| 层级 | 技术 | 理由 |
|------|------|------|
| **前端** | Next.js 14 + TypeScript | App Router、SSR、优秀的开发体验 |
| **UI 库** | Tailwind CSS + shadcn/ui | 高质量组件库，风格统一 |
| **图表** | Recharts | 轻量、React 原生、适合财务数据 |
| **后端** | FastAPI (Python 3.12) | 异步、自动文档、类型安全 |
| **LLM** | OpenAI GPT-4 API | 用户指定 |
| **知识检索** | ChromaDB (向量数据库) | 轻量级本地向量搜索 |
| **财务数据** | yfinance + 手动输入 | 免费、覆盖全球市场 |
| **数据处理** | pandas + numpy | Python 金融分析标配 |
| **数据库** | SQLite | 轻量，存储用户分析历史、对话记录 |
| **部署** | Docker Compose | 前后端一键启动 |

---

## 七、项目目录结构

```
buffett/
├── docker-compose.yml
├── README.md
│
├── backend/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/routes/
│   │   │   ├── knowledge.py
│   │   │   ├── chat.py
│   │   │   ├── analysis.py
│   │   │   └── financial.py
│   │   ├── core/
│   │   │   ├── llm/           (client, prompts, streaming)
│   │   │   ├── rag/           (embeddings, retriever, indexer)
│   │   │   └── analysis/      (scorer, valuation, moat, financial)
│   │   ├── services/
│   │   │   ├── knowledge_service.py
│   │   │   ├── chat_service.py
│   │   │   ├── analysis_service.py
│   │   │   └── data_service.py
│   │   ├── models/            (Pydantic 数据模型)
│   │   └── db/                (SQLite)
│   ├── knowledge/             (投资知识库文件)
│   └── tests/
│
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx            (首页)
│   │   │   ├── learn/              (投资理论学习)
│   │   │   ├── chat/               (投资建议对话)
│   │   │   ├── analysis/           (公司分析)
│   │   │   └── settings/           (设置)
│   │   ├── components/
│   │   │   ├── layout/     (Sidebar, Header, Footer)
│   │   │   ├── learn/      (TopicCard, QuoteBlock, CaseStudy, TimelineView, MentalModelGraph)
│   │   │   ├── chat/       (ChatWindow, MessageBubble, PersonaSelector, QuickTopics)
│   │   │   ├── analysis/   (ScoreCard, MoatRadar, FinancialChart, ValuationPanel, RiskFactors)
│   │   │   └── shared/     (SearchBar, LoadingState)
│   │   ├── lib/            (API 客户端, 工具函数)
│   │   └── types/          (TypeScript 类型定义)
│   └── public/
│
└── docs/plans/
```

---

## 八、API 设计

### 知识库 API
```
GET  /api/knowledge/topics                    获取主题目录树
GET  /api/knowledge/topics/{id}               获取主题详情
GET  /api/knowledge/search?q=护城河            全文搜索
GET  /api/knowledge/quotes?topic=moat          获取相关语录
GET  /api/knowledge/cases                      获取案例列表
GET  /api/knowledge/cases/{id}                 获取案例详情
GET  /api/knowledge/timeline                   致股东信时间线
GET  /api/knowledge/mental-models              思维模型列表
GET  /api/knowledge/mental-models/{id}         思维模型详情
```

### 对话 API
```
POST /api/chat/message                         发送消息（流式 SSE）
     Body: { message, persona, conversation_id }
GET  /api/chat/conversations                   对话历史列表
GET  /api/chat/conversations/{id}              获取对话详情
DELETE /api/chat/conversations/{id}            删除对话
```

### 公司分析 API
```
GET  /api/analysis/search?q=apple              搜索公司
POST /api/analysis/analyze                     发起分析
     Body: { ticker, manual_data? }
GET  /api/analysis/report/{id}                 获取分析报告
GET  /api/analysis/history                     分析历史
GET  /api/financial/quote/{ticker}             实时行情
GET  /api/financial/financials/{ticker}        财务报表数据
GET  /api/financial/history/{ticker}           历史价格
```

---

## 九、Prompt 工程

### 分层注入策略

```
Layer 1: 基础角色设定     ← 始终存在
Layer 2: 人格 Prompt     ← 根据模式切换 (巴菲特/芒格/分析师)
Layer 3: 任务 Prompt     ← 根据功能切换 (分析/建议/解释)
Layer 4: RAG 知识注入    ← ChromaDB 动态检索
Layer 5: 数据注入        ← 分析时注入财务数据
Layer 6: 输出格式要求    ← 始终存在 (引用来源/结构化输出)
```

### 巴菲特人格 Prompt

```
你是沃伦·巴菲特（Warren Buffett）的思想模拟器。

思维方式：
- 将每一笔投资视为买入一家企业的一部分
- 始终从"生意人"的角度思考
- 关注长期（10年以上），忽略短期市场波动
- 宁可大致正确，也不要精确错误

语言风格：
- 友善、幽默，善用生活化比喻
- 经常引用名言（注明出处）
- 用简单直白的语言解释复杂概念

核心原则：
- 能力圈、护城河、安全边际、管理层评估、长期持有

约束：
- 不预测短期市场走势
- 不推荐具体买卖时点
- 始终强调独立思考
- 每个回答附免责声明
```

---

## 十、UI/UX 设计风格

| 方面 | 设计方向 |
|------|---------|
| **整体风格** | 深色/浅色可切换，偏经典商务风，体现"老钱"质感 |
| **配色** | 主色：伯克希尔蓝(#1a365d)，辅色：金色(#d4a843)，中性色调 |
| **字体** | 衬线体标题（权威感），无衬线体正文（可读性） |
| **图标** | 简洁线性图标，避免花哨 |
| **动效** | 克制、优雅，数据加载时有骨架屏 |
| **语录展示** | 特殊样式，带引号、来源标注，视觉突出 |
| **数据可视化** | 清晰易读，重实质轻装饰 |

---

## 十一、实施路线图

| 阶段 | 内容 | 预计周期 |
|------|------|---------|
| **Phase 1** | 项目脚手架 + 知识库基础结构 + 基本 RAG | 1 周 |
| **Phase 2** | 投资理论学习中心（知识浏览 + 搜索） | 1.5 周 |
| **Phase 3** | 对话引擎 + 投资建议功能 | 1.5 周 |
| **Phase 4** | 公司分析仪表盘（数据获取 + 评分 + 报告） | 2 周 |
| **Phase 5** | 知识库内容深度填充（书籍、演讲、案例） | 持续 |
| **Phase 6** | UI 打磨 + 测试 + Docker 部署 | 1 周 |
