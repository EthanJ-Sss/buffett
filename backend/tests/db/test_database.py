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
