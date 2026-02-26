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
以下是相关的投资知识（来自巴菲特致股东信、芒格演讲、思维模型库）：
---
{retrieved_knowledge_chunks}
---

[Layer 5: Data (if applicable)]
以下是相关的财务数据或市场信息：
---
{financial_data}
---

[Layer 6: Conversation History]
以下是之前的对话记录：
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
