# Phase 1: 项目脚手架与开发环境

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 搭建 FastAPI 后端和 Next.js 前端的项目骨架，配置开发环境、依赖管理和基本目录结构。

**预估时间:** 0.5天

**依赖:** 无（第一个 Phase）

---

## 交付物

- [x] 后端 FastAPI 项目可启动（`uvicorn` 运行，访问 `/docs` 看到 Swagger UI）
- [x] 前端 Next.js 项目可启动（`npm run dev` 运行，访问首页）
- [x] 后端测试框架可运行（`pytest` 通过）
- [x] 前端测试框架可运行（`npm test` 通过）
- [x] Docker Compose 可一键启动前后端

---

## Task 1: 初始化后端 FastAPI 项目

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/requirements.txt`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`

**Step 1: 创建 `backend/requirements.txt`**

```txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
pydantic==2.9.0
pydantic-settings==2.5.0
python-dotenv==1.0.1
httpx==0.27.0
openai==1.50.0
chromadb==0.5.0
yfinance==0.2.40
pandas==2.2.0
numpy==1.26.0
sqlalchemy==2.0.35
aiosqlite==0.20.0
pytest==8.3.0
pytest-asyncio==0.24.0
```

**Step 2: 创建 `backend/pyproject.toml`**

```toml
[project]
name = "buffett-simulator-backend"
version = "0.1.0"
description = "巴菲特&芒格投资模拟器后端"
requires-python = ">=3.12"

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

**Step 3: 创建 `backend/app/config.py`**

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Buffett & Munger Investment Simulator"
    debug: bool = True
    openai_api_key: str = ""
    openai_model: str = "gpt-4"
    openai_base_url: str = "https://api.openai.com/v1"
    chromadb_path: str = "./data/chromadb"
    sqlite_url: str = "sqlite+aiosqlite:///./data/buffett.db"
    knowledge_base_path: str = "./knowledge"
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": ".env", "env_prefix": "BUFFETT_"}


settings = Settings()
```

**Step 4: 创建 `backend/app/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="基于 LLM 的巴菲特&芒格投资模拟器 API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.app_name}
```

**Step 5: 创建 `backend/.env.example`**

```env
BUFFETT_OPENAI_API_KEY=sk-your-key-here
BUFFETT_OPENAI_MODEL=gpt-4
BUFFETT_DEBUG=true
```

**Step 6: 验证后端启动**

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# 访问 http://localhost:8000/docs 应看到 Swagger UI
# 访问 http://localhost:8000/health 应返回 {"status": "ok", ...}
```

---

## Task 2: 初始化后端测试框架

**Files:**
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_health.py`

**Step 1: 创建 `backend/tests/conftest.py`**

```python
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
```

**Step 2: 创建 `backend/tests/test_health.py`**

```python
import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
```

**Step 3: 运行测试**

```bash
cd backend
pytest -v
# Expected: 1 passed
```

---

## Task 3: 创建后端目录结构

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/routes/__init__.py`
- Create: `backend/app/core/__init__.py`
- Create: `backend/app/core/llm/__init__.py`
- Create: `backend/app/core/rag/__init__.py`
- Create: `backend/app/core/analysis/__init__.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/db/__init__.py`

每个 `__init__.py` 为空文件，仅用于声明 Python 包结构。

---

## Task 4: 初始化前端 Next.js 项目

**Step 1: 使用 create-next-app 创建项目**

```bash
npx create-next-app@14 frontend --typescript --tailwind --eslint --app --src-dir --import-alias "@/*"
```

**Step 2: 安装核心依赖**

```bash
cd frontend
npm install recharts lucide-react class-variance-authority clsx tailwind-merge
npm install -D @types/node
```

**Step 3: 初始化 shadcn/ui**

```bash
npx shadcn-ui@latest init
# 选择: New York style, Slate color, CSS variables: yes
```

**Step 4: 安装 shadcn/ui 基础组件**

```bash
npx shadcn-ui@latest add button card input textarea tabs scroll-area separator badge tooltip dialog sheet
```

**Step 5: 验证前端启动**

```bash
npm run dev
# 访问 http://localhost:3000 应看到 Next.js 默认页面
```

---

## Task 5: 创建前端目录结构

**Files:**
- Create: `frontend/src/components/layout/` 目录
- Create: `frontend/src/components/learn/` 目录
- Create: `frontend/src/components/chat/` 目录
- Create: `frontend/src/components/analysis/` 目录
- Create: `frontend/src/components/shared/` 目录
- Create: `frontend/src/lib/api.ts`
- Create: `frontend/src/types/index.ts`

**Step 1: 创建 `frontend/src/lib/api.ts`**

```typescript
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}
```

**Step 2: 创建 `frontend/src/types/index.ts`**

```typescript
export interface KnowledgeTopic {
  id: string;
  title: string;
  category: string;
  author: "buffett" | "munger" | "shared";
  summary: string;
  tags: string[];
  related: string[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  persona?: "buffett" | "munger";
  references?: string[];
  timestamp: string;
}

export interface CompanyAnalysis {
  ticker: string;
  name: string;
  overall_score: number;
  business_quality: DimensionScore;
  financial_health: DimensionScore;
  management_quality: DimensionScore;
  valuation: DimensionScore;
}

export interface DimensionScore {
  score: number;
  weight: number;
  details: Record<string, number | string>;
}
```

**Step 3: 创建 `frontend/.env.local.example`**

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Task 6: 创建 Docker Compose 配置

**Files:**
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `frontend/Dockerfile`

**Step 1: 创建 `backend/Dockerfile`**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Step 2: 创建 `frontend/Dockerfile`**

```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
```

**Step 3: 创建 `docker-compose.yml`**

```yaml
version: "3.8"

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - BUFFETT_OPENAI_API_KEY=${BUFFETT_OPENAI_API_KEY}
      - BUFFETT_DEBUG=true
    volumes:
      - ./backend/knowledge:/app/knowledge
      - backend-data:/app/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    depends_on:
      - backend

volumes:
  backend-data:
```

**Step 4: 验证 Docker Compose 启动**

```bash
docker-compose up --build
# 后端: http://localhost:8000/health
# 前端: http://localhost:3000
```

---

## Task 7: 提交初始代码

```bash
git init
git add .
git commit -m "feat: phase 1 - project scaffolding with FastAPI backend and Next.js frontend"
```

---

## Review 检查清单

- [ ] `backend/` 能用 `uvicorn` 正常启动
- [ ] `backend/` 的 pytest 测试通过
- [ ] `frontend/` 能用 `npm run dev` 正常启动
- [ ] `docker-compose up` 能一键启动前后端
- [ ] `.env.example` 文件已创建（不包含真实密钥）
- [ ] 目录结构与设计文档一致
