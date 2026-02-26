---
title: "RAG 检索策略"
category: "framework"
author: "shared"
tags: ["rag", "retrieval", "technical"]
summary: "定义知识库检索的策略和上下文组装规则"
---

# RAG 检索策略

## 检索优先级
1. 精确匹配（topic id, quote id）
2. 语义相似度（ChromaDB 向量检索）
3. 标签匹配（tags 交集）
4. 关联推荐（related 字段）

## 上下文窗口分配
- System Prompt: ~500 tokens
- Persona Prompt: ~300 tokens
- RAG Context: ~2000 tokens
- User History: ~1000 tokens
- Response Budget: ~2000 tokens

## 检索参数
- top_k: 5 (默认检索前5个最相关文档)
- similarity_threshold: 0.7 (最低相似度阈值)
- max_context_length: 2000 tokens
