# 巴菲特 & 芒格投资模拟器 — 实施计划总览

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将设计文档拆分为 20 个可独立 Review 和交付的 Phase，逐步构建完整的投资模拟器 Web 应用。

**Architecture:** FastAPI (Python) 后端 + Next.js (TypeScript) 前端，前后端分离。后端集成 OpenAI GPT API、ChromaDB 向量检索、yfinance 财务数据；前端使用 shadcn/ui + Recharts。

**Tech Stack:** Python 3.12, FastAPI, OpenAI SDK, ChromaDB, yfinance, pandas, SQLite | Next.js 14, TypeScript, Tailwind CSS, shadcn/ui, Recharts

**设计文档:** [2025-02-25-buffett-munger-simulator-design.md](./2025-02-25-buffett-munger-simulator-design.md)

---

## Phase 总览

| Phase | 名称 | 类型 | 预估时间 | 依赖 |
|-------|------|------|---------|------|
| 1 | [项目脚手架与开发环境](./phase-01-project-scaffolding.md) | 基础设施 | 0.5天 | 无 |
| 2 | [知识库文件结构与元数据标准](./phase-02-knowledge-structure.md) | 数据架构 | 0.5天 | P1 |
| 3 | [知识库内容填充 — 巴菲特（深度版）](./phase-03-buffett-knowledge.md) | 内容 | 3-4天 | P2 |
| 4 | [知识库内容填充 — 芒格（深度版）](./phase-04-munger-knowledge.md) | 内容 | 3-4天 | P2 |
| 5 | [共享框架与 Prompt 模板](./phase-05-shared-frameworks-prompts.md) | 内容/引擎 | 1天 | P2 |
| 6 | [ChromaDB 向量数据库与嵌入服务](./phase-06-chromadb-embedding.md) | 后端核心 | 1天 | P1, P2 |
| 7 | [RAG 检索引擎](./phase-07-rag-retrieval-engine.md) | 后端核心 | 1天 | P6 |
| 8 | [OpenAI LLM 客户端与流式输出](./phase-08-llm-client-streaming.md) | 后端核心 | 1天 | P1 |
| 9 | [Prompt 引擎与人格系统](./phase-09-prompt-engine-persona.md) | 后端核心 | 1天 | P5, P7, P8 |
| 10 | [知识库后端 API](./phase-10-knowledge-api.md) | 后端 API | 1天 | P2, P6 |
| 11 | [前端布局与导航系统](./phase-11-frontend-layout.md) | 前端基础 | 1天 | P1 |
| 12 | [投资理论学习中心前端](./phase-12-learn-center-frontend.md) | 前端功能 | 1.5天 | P10, P11 |
| 13 | [对话引擎后端服务](./phase-13-chat-engine-backend.md) | 后端 API | 1天 | P7, P8, P9 |
| 14 | [投资建议对话前端](./phase-14-chat-frontend.md) | 前端功能 | 1天 | P11, P13 |
| 15 | [财务数据获取服务](./phase-15-financial-data-service.md) | 后端服务 | 1天 | P1 |
| 16 | [公司分析量化评分引擎](./phase-16-scoring-engine.md) | 后端核心 | 1天 | P5, P15 |
| 17 | [内在价值计算与估值模型](./phase-17-valuation-models.md) | 后端核心 | 1天 | P15, P16 |
| 18 | [AI 定性分析与报告生成](./phase-18-ai-analysis-report.md) | 后端 API | 1天 | P9, P16, P17 |
| 19 | [公司分析仪表盘前端](./phase-19-analysis-dashboard.md) | 前端功能 | 1.5天 | P11, P18 |
| 20 | [SQLite 持久化、Docker 部署与集成测试](./phase-20-persistence-deploy-test.md) | 基础设施 | 1.5天 | 全部 |

---

## 依赖关系图

```
P1 (脚手架)
├── P2 (知识库结构)
│   ├── P3 (巴菲特内容)
│   ├── P4 (芒格内容)
│   ├── P5 (共享框架+Prompt)
│   └── P6 (ChromaDB)
│       └── P7 (RAG引擎)
│           └── P9 (Prompt引擎) ← P5, P8
│               ├── P13 (对话后端) ← P7, P8
│               │   └── P14 (对话前端) ← P11
│               └── P18 (AI分析报告) ← P16, P17
│                   └── P19 (分析仪表盘) ← P11
├── P8 (LLM客户端)
├── P10 (知识库API) ← P2, P6
│   └── P12 (学习中心前端) ← P11
├── P11 (前端布局)
├── P15 (财务数据)
│   ├── P16 (评分引擎) ← P5
│   └── P17 (估值模型) ← P16
└── P20 (部署+测试) ← 全部
```

## 可并行执行的 Phase

以下 Phase 没有相互依赖，可以并行开发：

- **P3 + P4** — 巴菲特和芒格知识库内容可以同时编写
- **P6 + P8** — ChromaDB 和 LLM 客户端相互独立
- **P10 + P11** — 知识库 API 和前端布局可以并行
- **P12 + P13 + P15** — 学习中心前端、对话后端、财务数据服务相互独立

---

## Review 检查清单

每个 Phase 完成后，请检查：

- [ ] 所有文件路径是否正确创建
- [ ] 测试是否全部通过
- [ ] 代码风格是否一致
- [ ] API 接口是否符合设计文档定义
- [ ] 是否有硬编码的密钥或配置
- [ ] 提交信息是否清晰
