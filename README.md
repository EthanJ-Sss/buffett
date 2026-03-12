# 巴菲特 & 芒格投资模拟器

> 站在巨人的肩膀上思考投资

基于 LLM + RAG 架构的智能投资分析平台，以沃伦·巴菲特与查理·芒格的价值投资哲学为核心，提供投资理论学习、AI 对话咨询和上市公司深度量化分析三大功能模块。

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 目录

- [项目简介](#项目简介)
- [核心功能](#核心功能)
- [技术架构](#技术架构)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [配置说明](#配置说明)
- [API 文档](#api-文档)
- [分析框架详解](#分析框架详解)
- [开发指南](#开发指南)
- [免责声明](#免责声明)

---

## 项目简介

本项目是一个教育性投资模拟工具，将巴菲特与芒格数十年的投资智慧转化为可量化的分析框架，并结合大语言模型（LLM）与检索增强生成（RAG）技术，让用户能够：

- 系统学习价值投资理论与思维模型
- 与 AI 模拟的投资大师对话，获取启发式投资建议
- 用量化评分体系深度分析任意上市公司（美股 / 港股 / A 股）
- 导出专业的 PDF 分析报告

---

## 核心功能

### 📖 投资理论学习中心
- 巴菲特与芒格投资哲学的系统梳理
- 护城河理论、能力圈、安全边际等核心概念
- 芒格多元思维模型（Mental Models）精讲
- 经典案例分析（可口可乐、比亚迪、See's Candies 等）
- 基于 RAG 的知识库检索，回答更加准确有据

### 💬 投资建议对话
- 可切换"巴菲特模式"或"芒格模式"
- 基于知识库的上下文感知回答
- 流式输出，实时呈现 AI 思考过程
- 历史对话管理，支持多轮连续对话

### 📊 公司深度分析仪表盘
- **五维量化评分**：护城河 · 财务质量 · 管理层 · 估值 · 成长性
- **多种估值模型**：DCF 现金流折现、P/E 相对估值、P/B 账面价值、EV/EBITDA
- **风险预警系统**：高杠杆、负现金流、估值泡沫等自动识别
- **历史财务图表**：营收、净利润、ROE、净利率、自由现金流趋势
- **护城河雷达图**：五维得分可视化
- **AI 深度点评**：GPT-4 基于评分结果生成专业分析
- **PDF 报告导出**：一键生成专业投资分析报告
- **自定义数据上传**：内置 Prompt 模板，支持导入任意 LLM 返回的财务数据

---

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Next.js 14)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────────┐  │
│  │ 学习中心  │  │ 对话界面  │  │    公司分析仪表盘          │  │
│  │ /learn   │  │ /chat    │  │    /analysis              │  │
│  └──────────┘  └──────────┘  └──────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP / SSE (Server-Sent Events)
┌────────────────────────▼────────────────────────────────────┐
│                     后端 (FastAPI)                            │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                    API Routes                        │    │
│  │  /health  /knowledge  /chat  /financial  /analysis  │    │
│  └──────────────────────┬──────────────────────────────┘    │
│                         │                                    │
│  ┌──────────┐  ┌────────▼────────┐  ┌───────────────────┐  │
│  │  RAG 引擎 │  │   LLM Client    │  │   分析引擎         │  │
│  │ ChromaDB │  │ OpenAI GPT-4    │  │  scorer.py        │  │
│  │ 向量检索  │  │ 流式/非流式输出  │  │  valuation.py     │  │
│  └──────────┘  └─────────────────┘  │  risk_checker.py  │  │
│                                     └───────────────────┘  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              数据层                                  │    │
│  │  SQLite (对话历史)    yfinance (实时财务数据)          │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| **前端框架** | Next.js | 14.2 | React SSR/CSR 框架 |
| **UI 组件** | shadcn/ui + Radix UI | latest | 无障碍 UI 组件库 |
| **样式** | Tailwind CSS | 3.4 | 原子化 CSS |
| **图表** | Recharts | 3.7 | 财务数据可视化 |
| **后端框架** | FastAPI | 0.115 | 高性能异步 API |
| **LLM** | OpenAI GPT-4 | 1.50 | 智能分析与对话 |
| **向量数据库** | ChromaDB | 0.5 | 知识库向量检索 |
| **金融数据** | yfinance | 0.2.40 | 实时财务数据获取 |
| **关系数据库** | SQLite + aiosqlite | - | 对话历史持久化 |
| **数据处理** | Pandas + NumPy | 2.2 / 1.26 | 财务数据计算 |
| **容器化** | Docker + Compose | - | 一键部署 |

---

## 项目结构

```
buffett/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/routes/         # API 路由层
│   │   │   ├── health.py       # 健康检查
│   │   │   ├── knowledge.py    # 知识库查询
│   │   │   ├── chat.py         # 对话接口 (SSE 流式)
│   │   │   ├── financial.py    # 财务数据接口
│   │   │   └── analysis.py     # 公司分析接口
│   │   ├── core/
│   │   │   ├── llm/            # LLM 客户端
│   │   │   │   ├── client.py   # OpenAI 封装
│   │   │   │   ├── prompt_engine.py  # Prompt 管理
│   │   │   │   └── streaming.py      # SSE 流式输出
│   │   │   ├── rag/            # RAG 检索增强生成
│   │   │   │   ├── chroma_client.py  # ChromaDB 客户端
│   │   │   │   ├── indexer.py        # 文档索引
│   │   │   │   ├── retriever.py      # 语义检索
│   │   │   │   ├── chunker.py        # 文档分块
│   │   │   │   └── context_builder.py # 上下文构建
│   │   │   └── analysis/       # 分析引擎
│   │   │       ├── scorer.py   # 五维评分系统
│   │   │       ├── valuation.py # 多模型估值
│   │   │       └── risk_checker.py  # 风险检测
│   │   ├── services/           # 业务服务层
│   │   │   ├── analysis_service.py  # 分析编排
│   │   │   └── data_service.py      # 数据获取
│   │   ├── db/                 # 数据库层
│   │   │   └── models.py       # SQLAlchemy 模型
│   │   ├── models/             # Pydantic 数据模型
│   │   └── config.py           # 应用配置
│   ├── knowledge/              # 知识库文档 (Markdown/YAML)
│   ├── tests/                  # 测试套件
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js 前端
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx        # 首页
│   │   │   ├── learn/          # 学习中心
│   │   │   ├── chat/           # 对话页面
│   │   │   └── analysis/       # 分析仪表盘
│   │   ├── components/
│   │   │   ├── analysis/       # 分析组件
│   │   │   │   ├── score-card.tsx    # 综合评分卡
│   │   │   │   ├── moat-radar.tsx    # 护城河雷达图
│   │   │   │   ├── financial-chart.tsx # 历史财务图表
│   │   │   │   ├── valuation-panel.tsx # 估值面板
│   │   │   │   ├── risk-factors.tsx  # 风险因素
│   │   │   │   ├── ai-analysis.tsx   # AI 分析展示
│   │   │   │   └── pdf-report.tsx    # PDF 报告模板
│   │   │   ├── chat/           # 聊天组件
│   │   │   └── layout/         # 布局组件
│   │   └── lib/
│   │       ├── api.ts          # API 调用封装
│   │       └── pdf-export.ts   # PDF 导出工具
│   └── package.json
├── docs/                       # 文档
├── docker-compose.yml          # 开发环境
├── docker-compose.prod.yml     # 生产环境
└── README.md
```

---

## 快速开始

### 前置要求

- Python 3.12+
- Node.js 20+
- OpenAI API Key（或兼容接口）

### 方式一：Docker Compose（推荐）

```bash
# 1. 克隆仓库
git clone https://github.com/EthanJ-Sss/buffett.git
cd buffett

# 2. 创建环境变量文件
cp backend/.env.example backend/.env
# 编辑 .env，填入你的 OpenAI API Key

# 3. 一键启动（生产模式）
docker-compose -f docker-compose.prod.yml up --build

# 4. 访问应用
# 前端: http://localhost:3000
# 后端 API: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 方式二：手动启动（开发模式）

**启动后端：**

```bash
cd backend

# 创建并激活虚拟环境
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**启动前端：**

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 [http://localhost:3000](http://localhost:3000) 开始使用。

---

## 配置说明

### 环境变量（`backend/.env`）

```env
# LLM 配置（必填）
BUFFETT_OPENAI_API_KEY=sk-your-openai-api-key
BUFFETT_OPENAI_MODEL=gpt-4          # 推荐 gpt-4 或 gpt-4o
BUFFETT_OPENAI_BASE_URL=https://api.openai.com/v1  # 支持自定义代理

# 数据库
BUFFETT_SQLITE_URL=sqlite+aiosqlite:///./data/buffett.db

# 向量数据库
BUFFETT_CHROMADB_PATH=./data/chromadb

# 调试模式
BUFFETT_DEBUG=true
```

> **兼容国内代理**：将 `BUFFETT_OPENAI_BASE_URL` 替换为你的代理地址（如 `https://api.your-proxy.com/v1`），即可使用任何 OpenAI 兼容接口。

### 前端环境变量（可选）

```env
# frontend/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## API 文档

启动后端后访问 [http://localhost:8000/docs](http://localhost:8000/docs) 查看完整 Swagger 文档。

### 主要接口

| 方法 | 路径 | 描述 |
|------|------|------|
| `GET` | `/health` | 健康检查 |
| `GET` | `/api/knowledge/topics` | 获取知识库主题列表 |
| `GET` | `/api/knowledge/{topic}` | 获取指定主题内容 |
| `POST` | `/api/chat/conversations` | 创建新对话 |
| `POST` | `/api/chat/conversations/{id}/messages` | 发送消息（SSE 流式） |
| `GET` | `/api/financial/{ticker}/historical` | 获取历史财务数据 |
| `POST` | `/api/analysis/analyze` | 深度分析上市公司 |

### 分析接口示例

```bash
# 分析苹果公司
curl -X POST http://localhost:8000/api/analysis/analyze \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL"}'

# 使用自定义财务数据分析
curl -X POST http://localhost:8000/api/analysis/analyze \
  -H "Content-Type: application/json" \
  -d '{"ticker": "CUSTOM", "custom_data": {...}}'
```

---

## 分析框架详解

### 五维评分体系

参照巴菲特-芒格投资框架，从以下五个维度对公司进行量化评分（满分 100 分）：

| 维度 | 权重 | 核心指标 |
|------|------|----------|
| **护城河** | 25% | 毛利率、净利率、ROE 稳定性、品牌溢价 |
| **财务质量** | 25% | 自由现金流、债务水平、资产回报率 |
| **管理层** | 20% | 资本分配效率、ROE 长期趋势 |
| **估值** | 20% | 安全边际、P/E、P/B、DCF |
| **成长性** | 10% | 营收增速、盈利增速、FCF 增速 |

### 估值模型

系统内置四种估值方法，综合计算内在价值与安全边际：

1. **DCF（现金流折现）**：以自由现金流为基础，10 年预测 + 永续增长
2. **P/E 相对估值**：基于历史平均 P/E 与行业对标
3. **P/B 账面价值**：适用于金融、资产密集型企业
4. **EV/EBITDA**：企业价值综合评估

### 风险预警

自动检测以下风险因素：

- 高杠杆风险（负债权益比 > 2）
- 现金流枯竭（FCF 持续为负）
- 估值泡沫（PE 显著高于历史均值）
- 盈利能力下滑（ROE/毛利率持续恶化）
- 增长停滞（收入/利润零增长或负增长）

### 自定义数据分析工作流

当 yfinance 无法获取数据时（如非上市公司、港股、A 股数据不完整），可使用内置 Prompt 模板：

1. 在分析页面点击「自定义数据分析」
2. 复制 Prompt 模板，填入公司名称
3. 将 Prompt 发送给任意 LLM（ChatGPT / Claude / Gemini）
4. 将返回的 JSON 粘贴到输入框
5. 点击「使用自定义数据分析」

---

## 开发指南

### 运行测试

```bash
cd backend
pytest tests/ -v

# 只运行特定测试
pytest tests/services/test_analysis_service.py -v
```

### 添加知识库内容

在 `backend/knowledge/` 目录下添加 Markdown 或 YAML 文件，重启后端后会自动索引：

```
backend/knowledge/
├── buffett/        # 巴菲特相关理论
├── munger/         # 芒格思维模型
└── cases/          # 经典投资案例
```

### 代码风格

- 后端：遵循 PEP 8，使用 `ruff` 格式化
- 前端：使用 ESLint + Prettier，TypeScript 严格模式

---

## 免责声明

> **重要提示**：本项目为纯教育性工具，旨在帮助用户学习和理解价值投资理念。
>
> - 所有分析结果、评分、估值均为模型计算结果，**不构成任何投资建议**
> - 历史财务数据来源于公开渠道，可能存在延迟或误差
> - 投资有风险，请在做出任何投资决策前咨询专业财务顾问
> - 项目中的"巴菲特"、"芒格"AI 角色为风格模拟，与真实人物观点无关

---

## License

MIT License © 2026
