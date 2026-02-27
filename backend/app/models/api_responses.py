from pydantic import BaseModel
from app.models.knowledge import (
    KnowledgeEntry,
    TopicTreeNode,
    Quote,
    CaseStudy,
)


class TopicTreeResponse(BaseModel):
    tree: list[TopicTreeNode]


class TopicDetailResponse(BaseModel):
    entry: KnowledgeEntry
    content: str
    related_entries: list[KnowledgeEntry] = []
    quotes: list[Quote] = []


class SearchResultItem(BaseModel):
    entry_id: str
    title: str
    summary: str
    score: float
    author: str


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
    total: int


class QuoteListResponse(BaseModel):
    quotes: list[Quote]
    total: int


class CaseListResponse(BaseModel):
    cases: list[CaseStudy]
    total: int


class CaseDetailResponse(BaseModel):
    case: CaseStudy
    content: str


class TimelineEntry(BaseModel):
    year: int
    decade: str
    key_themes: list[str]
    key_quotes: list[str]
    file: str


class TimelineResponse(BaseModel):
    entries: list[TimelineEntry]


class MentalModelSummary(BaseModel):
    id: str
    name: str
    discipline: str
    tags: list[str] = []


class MentalModelListResponse(BaseModel):
    models: list[MentalModelSummary]
    total: int


class MentalModelDetailResponse(BaseModel):
    id: str
    name: str
    discipline: str
    content: str
    related_models: list[str] = []
