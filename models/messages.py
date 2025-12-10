from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime
from .base import AgentRole


class ChatMessage(BaseModel):
    """Message model for chat interactions"""

    id: str = Field(default_factory=lambda: datetime.now().isoformat())
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    attachments: List[str] = Field(default_factory=list)  # File paths or URLs


class AgentMessage(BaseModel):
    """Internal message between agents"""

    sender: AgentRole
    receiver: Optional[AgentRole] = None  # None means broadcast
    content: Dict[str, Any]
    message_type: str  # 'request', 'response', 'notification'
    correlation_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    priority: int = Field(default=5, ge=1, le=10)