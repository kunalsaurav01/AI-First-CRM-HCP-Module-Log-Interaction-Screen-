"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum


class SentimentEnum(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class InteractionTypeEnum(str, Enum):
    MEETING = "meeting"
    CALL = "call"
    EMAIL = "email"
    CONFERENCE = "conference"
    VIRTUAL = "virtual"


# ─────────────────────────────── HCP Schemas ────────────────────────────────

class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    territory: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ──────────────────────────── Interaction Schemas ────────────────────────────

class InteractionBase(BaseModel):
    hcp_id: int
    interaction_type: InteractionTypeEnum
    date: datetime
    attendees: Optional[List[str]] = []
    topics_discussed: Optional[str] = None
    sentiment: Optional[SentimentEnum] = SentimentEnum.NEUTRAL
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    materials_shared: Optional[List[Any]] = []
    samples_distributed: Optional[List[Any]] = []


class InteractionCreate(InteractionBase):
    raw_chat_input: Optional[str] = None


class InteractionUpdate(BaseModel):
    interaction_type: Optional[InteractionTypeEnum] = None
    date: Optional[datetime] = None
    attendees: Optional[List[str]] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    materials_shared: Optional[List[Any]] = None
    samples_distributed: Optional[List[Any]] = None


class InteractionResponse(InteractionBase):
    id: int
    ai_summary: Optional[str] = None
    ai_suggested_followups: Optional[List[str]] = []
    raw_chat_input: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    hcp: Optional[HCPResponse] = None

    class Config:
        from_attributes = True


# ──────────────────────────── AI / Agent Schemas ────────────────────────────

class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class AgentChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique session identifier")
    message: str
    conversation_history: Optional[List[ChatMessage]] = []


class AgentChatResponse(BaseModel):
    session_id: str
    response: str
    extracted_data: Optional[dict] = None
    tool_used: Optional[str] = None
    interaction_saved: bool = False
    interaction_id: Optional[int] = None


class ExtractedInteractionData(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    materials_shared: Optional[List[str]] = []
    samples_distributed: Optional[List[str]] = []
    ai_summary: Optional[str] = None
    ai_suggested_followups: Optional[List[str]] = []
