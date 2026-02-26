from enum import Enum

from pydantic import BaseModel


class KnowledgeCategory(str, Enum):
    INVESTMENT_PHILOSOPHY = "investment_philosophy"
    MENTAL_MODEL = "mental_model"
    CASE_STUDY = "case_study"
    LETTER = "letter"
    SPEECH = "speech"
    INTERVIEW = "interview"
    FRAMEWORK = "framework"
    QUOTE = "quote"


class KnowledgeAuthor(str, Enum):
    BUFFETT = "buffett"
    MUNGER = "munger"
    SHARED = "shared"


class KnowledgeEntry(BaseModel):
    id: str
    title: str
    category: KnowledgeCategory
    author: KnowledgeAuthor
    sources: list[str] = []
    related: list[str] = []
    tags: list[str] = []
    summary: str = ""
    content_path: str = ""


class TopicTreeNode(BaseModel):
    id: str
    label: str
    children: list["TopicTreeNode"] = []
    entry_id: str | None = None


class Quote(BaseModel):
    id: str
    text: str
    author: KnowledgeAuthor
    source: str
    year: int | None = None
    topics: list[str] = []


class CaseStudy(BaseModel):
    id: str
    title: str
    company: str
    author: KnowledgeAuthor
    outcome: str
    year_start: int
    year_end: int | None = None
    summary: str
    content_path: str
    tags: list[str] = []
