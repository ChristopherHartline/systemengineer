from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_anthropic import ChatAnthropic
from models.base import AgentState, AgentRole
from models.messages import AgentMessage
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the system engineering workflow"""

    def __init__(self, role: AgentRole, name: Optional[str] = None):
        self.role = role
        self.name = name or role.value
        self.llm = self._initialize_llm()
        self.logger = logging.getLogger(f"{__name__}.{self.name}")

    def _initialize_llm(self) -> ChatAnthropic:
        """Initialize the Claude LLM"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

        return ChatAnthropic(
            anthropic_api_key=api_key,
            model="claude-3-5-sonnet-20240620",
            max_tokens=4000,
            temperature=0.7,
        )

    @abstractmethod
    async def process(self, state: AgentState) -> AgentState:
        """Process the current state and return updated state"""
        pass

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        pass

    def create_messages(self, state: AgentState) -> List[BaseMessage]:
        """Create message list for LLM from state"""
        messages = [SystemMessage(content=self.get_system_prompt())]

        for msg in state.messages[-10:]:  # Keep last 10 messages for context
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))

        return messages

    async def invoke_llm(self, messages: List[BaseMessage]) -> str:
        """Invoke the LLM with the given messages"""
        try:
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            self.logger.error(f"LLM invocation failed: {e}")
            raise

    def log_activity(self, activity: str, details: Optional[Dict[str, Any]] = None):
        """Log agent activity"""
        log_message = f"[{self.name}] {activity}"
        if details:
            log_message += f" | Details: {details}"
        self.logger.info(log_message)