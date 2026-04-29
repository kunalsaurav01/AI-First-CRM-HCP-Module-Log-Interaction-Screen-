"""
SQLAlchemy ORM Models for CRM HCP Module
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
import enum

Base = declarative_base()


class SentimentEnum(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class InteractionTypeEnum(str, enum.Enum):
    MEETING = "meeting"
    CALL = "call"
    EMAIL = "email"
    CONFERENCE = "conference"
    VIRTUAL = "virtual"


class HCP(Base):
    """Healthcare Professional model"""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255))
    institution = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    territory = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    """HCP Interaction log model"""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    interaction_type = Column(Enum(InteractionTypeEnum), nullable=False)
    date = Column(DateTime, nullable=False)
    attendees = Column(JSON, default=list)
    topics_discussed = Column(Text)
    ai_summary = Column(Text)          # LLM-generated summary
    sentiment = Column(Enum(SentimentEnum), default=SentimentEnum.NEUTRAL)
    outcomes = Column(Text)
    follow_up_actions = Column(Text)
    ai_suggested_followups = Column(JSON, default=list)  # LLM suggestions
    materials_shared = Column(JSON, default=list)
    samples_distributed = Column(JSON, default=list)
    raw_chat_input = Column(Text)       # Original chat if logged via chat
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")


class Material(Base):
    """Marketing/clinical materials"""
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100))
    product = Column(String(255))
    description = Column(Text)


class Sample(Base):
    """Drug/product samples"""
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(255), nullable=False)
    lot_number = Column(String(100))
    quantity = Column(Integer)
    unit = Column(String(50))
