# Phase 20: SQLite 持久化、Docker 部署与集成测试

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将内存存储迁移到 SQLite 持久化，完善 Docker 部署配置，编写端到端集成测试，并进行最终的 UI 打磨。

**预估时间:** 1.5天

**依赖:** 所有前序 Phase

---

## 交付物

- [x] SQLite 数据库表结构和 ORM 模型完成
- [x] 对话历史持久化迁移完成
- [x] 分析报告持久化迁移完成
- [x] Docker Compose 生产配置完成
- [x] 端到端集成测试完成
- [x] 最终 UI 打磨完成
- [x] README.md 完善

---

## Task 1: SQLite 数据库模型

**Files:**
- Create: `backend/app/db/models.py`
- Create: `backend/app/db/database.py`
- Test: `backend/tests/db/test_database.py`

**Step 1: 创建数据库连接**

```python
# backend/app/db/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(settings.sqlite_url, echo=settings.debug)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
```

**Step 2: 创建 ORM 模型**

```python
# backend/app/db/models.py
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class ConversationDB(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True)
    title = Column(String, default="")
    persona = Column(String, default="buffett")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship("MessageDB", back_populates="conversation", cascade="all, delete-orphan")


class MessageDB(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True)
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    persona = Column(String, nullable=True)
    references = Column(JSON, default=[])
    timestamp = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("ConversationDB", back_populates="messages")


class AnalysisReportDB(Base):
    __tablename__ = "analysis_reports"

    id = Column(String, primary_key=True)
    ticker = Column(String, nullable=False, index=True)
    company_name = Column(String, nullable=False)
    overall_score = Column(Float)
    report_data = Column(JSON, nullable=False)  # full report as JSON
    created_at = Column(DateTime, default=datetime.utcnow)
```

**Step 3: 编写数据库测试**

```python
# backend/tests/db/test_database.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.db.database import Base
from app.db.models import ConversationDB, MessageDB, AnalysisReportDB


@pytest.fixture
async def db_session(tmp_path):
    db_url = f"sqlite+aiosqlite:///{tmp_path}/test.db"
    engine = create_async_engine(db_url)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_maker = async_sessionmaker(engine, class_=AsyncSession)
    async with session_maker() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_create_conversation(db_session):
    conv = ConversationDB(id="test-conv-1", title="测试对话", persona="buffett")
    db_session.add(conv)
    await db_session.commit()

    result = await db_session.get(ConversationDB, "test-conv-1")
    assert result is not None
    assert result.title == "测试对话"


@pytest.mark.asyncio
async def test_create_message(db_session):
    conv = ConversationDB(id="test-conv-2", title="测试")
    db_session.add(conv)
    await db_session.commit()

    msg = MessageDB(
        id="msg-1",
        conversation_id="test-conv-2",
        role="user",
        content="什么是护城河？",
    )
    db_session.add(msg)
    await db_session.commit()

    result = await db_session.get(MessageDB, "msg-1")
    assert result.content == "什么是护城河？"


@pytest.mark.asyncio
async def test_create_report(db_session):
    report = AnalysisReportDB(
        id="report-1",
        ticker="AAPL",
        company_name="Apple Inc.",
        overall_score=78.5,
        report_data={"scores": {}, "ai_analysis": "test"},
    )
    db_session.add(report)
    await db_session.commit()

    result = await db_session.get(AnalysisReportDB, "report-1")
    assert result.ticker == "AAPL"
    assert result.overall_score == 78.5
```

**Step 4: 运行测试**

```bash
pytest tests/db/test_database.py -v
# Expected: 3 passed
```

---

## Task 2: 迁移 ChatService 到 SQLite

**Files:**
- Modify: `backend/app/services/chat_service.py`

将 `self._conversations: dict` 内存存储替换为 SQLite 数据库操作：
- `process_message` → 创建/更新 Conversation 和 Message 记录
- `list_conversations` → 查询 conversations 表
- `get_conversation` → 查询特定对话及其消息
- `delete_conversation` → 删除对话和级联删除消息

---

## Task 3: 迁移 AnalysisService 到 SQLite

**Files:**
- Modify: `backend/app/services/analysis_service.py`

将 `self._reports: dict` 内存存储替换为 SQLite 数据库操作：
- `analyze` → 保存报告到 analysis_reports 表
- `get_report` → 查询报告
- `list_reports` → 查询历史记录

---

## Task 4: 应用启动初始化

**Files:**
- Modify: `backend/app/main.py`

**Step 1: 添加启动事件**

```python
from contextlib import asynccontextmanager
from app.db.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(lifespan=lifespan, ...)
```

---

## Task 5: Docker 生产配置完善

**Files:**
- Modify: `docker-compose.yml`
- Modify: `backend/Dockerfile`
- Modify: `frontend/Dockerfile`
- Create: `docker-compose.prod.yml`
- Create: `.dockerignore`

**Step 1: 创建生产 Docker Compose**

```yaml
# docker-compose.prod.yml
version: "3.8"

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - BUFFETT_OPENAI_API_KEY=${BUFFETT_OPENAI_API_KEY}
      - BUFFETT_DEBUG=false
      - BUFFETT_CORS_ORIGINS=["http://localhost:3000"]
    volumes:
      - ./backend/knowledge:/app/knowledge:ro
      - backend-data:/app/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    depends_on:
      backend:
        condition: service_healthy

volumes:
  backend-data:
```

**Step 2: 创建前端生产 Dockerfile**

```dockerfile
# frontend/Dockerfile.prod
FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production

COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public

EXPOSE 3000

CMD ["node", "server.js"]
```

**Step 3: 创建 `.dockerignore`**

```
node_modules
.next
__pycache__
*.pyc
.env
data/
.git
```

---

## Task 6: 端到端集成测试

**Files:**
- Create: `backend/tests/integration/test_full_flow.py`

**Step 1: 编写集成测试**

```python
# backend/tests/integration/test_full_flow.py
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_knowledge_topics_endpoint(client):
    response = await client.get("/api/knowledge/topics")
    assert response.status_code == 200
    assert "tree" in response.json()


@pytest.mark.asyncio
async def test_knowledge_search_endpoint(client):
    response = await client.get("/api/knowledge/search?q=投资")
    assert response.status_code == 200
    assert "results" in response.json()


@pytest.mark.asyncio
async def test_chat_conversations_endpoint(client):
    response = await client.get("/api/chat/conversations")
    assert response.status_code == 200
    assert "conversations" in response.json()


@pytest.mark.asyncio
async def test_analysis_history_endpoint(client):
    response = await client.get("/api/analysis/history")
    assert response.status_code == 200
    assert "reports" in response.json()
```

**Step 2: 运行集成测试**

```bash
pytest tests/integration/ -v
# Expected: all passed
```

---

## Task 7: 完善 README.md

**Files:**
- Create: `README.md`

**内容包含：**

```markdown
# 巴菲特 & 芒格投资模拟器

基于 LLM 的巴菲特&芒格投资模拟器 Web 应用。

## 功能

- 📖 **投资理论学习中心** — 深入学习巴菲特与芒格的投资哲学
- 💬 **投资建议对话** — 与 AI 模拟的巴菲特或芒格对话
- 📊 **公司分析仪表盘** — 用巴菲特-芒格框架分析上市公司

## 快速开始

### 环境要求
- Python 3.12+
- Node.js 20+
- OpenAI API Key

### 方式一：Docker Compose（推荐）
[docker-compose 启动步骤]

### 方式二：手动启动
[后端和前端分别启动步骤]

## 配置
[环境变量说明]

## 项目结构
[目录结构说明]

## 技术栈
[技术列表]

## 免责声明
本应用为教育性投资模拟工具，不构成任何投资建议。
```

---

## Task 8: UI 最终打磨

**Files:**
- Review and fix: 所有前端组件的样式一致性
- 确保：深色/浅色主题一致、骨架屏加载、错误提示、空状态

**检查项：**
- [ ] 所有页面有合适的 loading 状态
- [ ] 所有 API 错误有用户友好的提示
- [ ] 空数据状态有提示（"暂无对话记录"等）
- [ ] 深色模式下所有组件样式正确
- [ ] 移动端基本可用

---

## Task 9: 最终提交

```bash
git add .
git commit -m "feat: phase 20 - SQLite persistence, Docker deployment, integration tests, and README"
```

---

## Review 检查清单

- [ ] SQLite 数据库自动创建和初始化
- [ ] 对话历史在重启后仍然存在
- [ ] 分析报告在重启后仍然存在
- [ ] `docker-compose up` 一键启动成功
- [ ] 生产 Dockerfile 构建成功
- [ ] 所有集成测试通过
- [ ] README 内容完整，新手可按步骤运行
- [ ] 无硬编码的 API Key
- [ ] `.env.example` 文件包含所有必要变量

---

## 项目完成标准

所有 20 个 Phase 完成后，项目应满足：

1. **功能完整性** — 三大核心功能（学习、对话、分析）全部可用
2. **代码质量** — 测试覆盖核心逻辑，类型安全，无明显错误
3. **用户体验** — 现代化 UI，流畅的交互，合理的加载状态
4. **可部署性** — Docker 一键部署，配置文件完整
5. **可维护性** — 代码结构清晰，知识库可持续扩充
