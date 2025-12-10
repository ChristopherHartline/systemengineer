"""
Chat History Models for Database Storage
Supports both Postgres (structured) and LanceDB (vector embeddings)
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


# SQLAlchemy Models (Postgres)
class ChatSession(Base):
    """Chat session metadata"""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(String(255), nullable=True, index=True)  # For future auth
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    title = Column(String(500), nullable=True)  # Auto-generated from first message
    metadata = Column(JSON, nullable=True)  # Additional session context

    # Relationship to messages
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    """Individual chat messages"""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), ForeignKey("chat_sessions.session_id"), nullable=False, index=True)
    message_id = Column(String(255), unique=True, nullable=False, index=True)
    role = Column(String(50), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    # File attachments
    file_path = Column(String(500), nullable=True)
    file_type = Column(String(50), nullable=True)
    file_name = Column(String(255), nullable=True)

    # Processing metadata
    intent = Column(String(100), nullable=True)  # Detected intent (from router)
    processing_time = Column(Integer, nullable=True)  # Time in milliseconds
    output_files = Column(JSON, nullable=True)  # List of generated files
    metadata = Column(JSON, nullable=True)  # Additional message context

    # Relationship to session
    session = relationship("ChatSession", back_populates="messages")


# Pydantic Models (for API)
class ChatMessageCreate(BaseModel):
    """Create new chat message"""
    session_id: str
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str
    file_path: Optional[str] = None
    file_type: Optional[str] = None
    file_name: Optional[str] = None
    intent: Optional[str] = None
    output_files: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatMessageResponse(BaseModel):
    """Chat message response"""
    id: int
    message_id: str
    session_id: str
    role: str
    content: str
    timestamp: datetime
    file_path: Optional[str] = None
    file_type: Optional[str] = None
    file_name: Optional[str] = None
    intent: Optional[str] = None
    processing_time: Optional[int] = None
    output_files: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class ChatSessionCreate(BaseModel):
    """Create new chat session"""
    session_id: str
    user_id: Optional[str] = None
    title: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatSessionResponse(BaseModel):
    """Chat session response"""
    id: int
    session_id: str
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    title: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    message_count: int = 0

    class Config:
        from_attributes = True


class ChatSessionWithMessages(ChatSessionResponse):
    """Chat session with full message history"""
    messages: List[ChatMessageResponse] = []


# LanceDB Schema (for vector search)
class ChatMessageVector(BaseModel):
    """Vector representation for semantic search"""
    message_id: str
    session_id: str
    role: str
    content: str
    timestamp: str  # ISO format
    vector: List[float]  # Embedding vector
    intent: Optional[str] = None
    file_type: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
