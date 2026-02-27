from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Persona(str, Enum):
    BUFFETT = "buffett"
    MUNGER = "munger"


class ChatMessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    id: str = ""
    role: ChatMessageRole
    content: str
    persona: Persona | None = None
    references: list[dict] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    id: str
    title: str = ""
    persona: Persona = Persona.BUFFETT
    messages: list[ChatMessage] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    message: str
    persona: Persona = Persona.BUFFETT
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    message: ChatMessage
    sources: list[dict] = []
