"""
Chat History Manager
Manages chat persistence using both Postgres (structured) and LanceDB (vector search)
"""

import os
import uuid
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, func, desc
import lancedb

from models.chat_history import (
    Base,
    ChatSession,
    ChatMessage,
    ChatMessageCreate,
    ChatMessageResponse,
    ChatSessionCreate,
    ChatSessionResponse,
    ChatSessionWithMessages,
)

logger = logging.getLogger(__name__)


class ChatHistoryManager:
    """Manages chat history with dual storage: Postgres (structured) + LanceDB (vector)"""

    def __init__(
        self,
        postgres_url: Optional[str] = None,
        lancedb_path: Optional[str] = None,
    ):
        """
        Initialize chat history manager

        Args:
            postgres_url: PostgreSQL connection URL (defaults to env var)
            lancedb_path: Path to LanceDB storage (defaults to ./storage/lancedb)
        """
        # Postgres setup
        self.postgres_url = postgres_url or os.getenv(
            "POSTGRES_URL",
            "postgresql+asyncpg://localhost/systemengineer"
        )
        self.engine = create_async_engine(self.postgres_url, echo=False)
        self.async_session = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

        # LanceDB setup
        self.lancedb_path = lancedb_path or "./storage/lancedb"
        Path(self.lancedb_path).mkdir(parents=True, exist_ok=True)
        self.lance_db = lancedb.connect(self.lancedb_path)
        self.vector_table_name = "chat_messages"

    async def initialize(self):
        """Initialize database tables"""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    async def close(self):
        """Close database connections"""
        await self.engine.dispose()

    # Session Management
    async def create_session(
        self,
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
        title: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ChatSessionResponse:
        """Create a new chat session"""
        if not session_id:
            session_id = str(uuid.uuid4())

        async with self.async_session() as session:
            db_session = ChatSession(
                session_id=session_id,
                user_id=user_id,
                title=title or "New Chat",
                metadata=metadata or {},
            )
            session.add(db_session)
            await session.commit()
            await session.refresh(db_session)

            return ChatSessionResponse(
                id=db_session.id,
                session_id=db_session.session_id,
                user_id=db_session.user_id,
                created_at=db_session.created_at,
                updated_at=db_session.updated_at,
                title=db_session.title,
                metadata=db_session.metadata,
                message_count=0,
            )

    async def get_session(self, session_id: str) -> Optional[ChatSessionResponse]:
        """Get session by ID"""
        async with self.async_session() as session:
            result = await session.execute(
                select(ChatSession).where(ChatSession.session_id == session_id)
            )
            db_session = result.scalar_one_or_none()

            if not db_session:
                return None

            # Count messages
            msg_count = await session.execute(
                select(func.count(ChatMessage.id)).where(
                    ChatMessage.session_id == session_id
                )
            )
            count = msg_count.scalar()

            return ChatSessionResponse(
                id=db_session.id,
                session_id=db_session.session_id,
                user_id=db_session.user_id,
                created_at=db_session.created_at,
                updated_at=db_session.updated_at,
                title=db_session.title,
                metadata=db_session.metadata,
                message_count=count,
            )

    async def list_sessions(
        self,
        user_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[ChatSessionResponse]:
        """List chat sessions"""
        async with self.async_session() as session:
            query = select(ChatSession).order_by(desc(ChatSession.updated_at))

            if user_id:
                query = query.where(ChatSession.user_id == user_id)

            query = query.limit(limit).offset(offset)
            result = await session.execute(query)
            sessions = result.scalars().all()

            # Get message counts for each session
            session_responses = []
            for db_session in sessions:
                msg_count = await session.execute(
                    select(func.count(ChatMessage.id)).where(
                        ChatMessage.session_id == db_session.session_id
                    )
                )
                count = msg_count.scalar()

                session_responses.append(
                    ChatSessionResponse(
                        id=db_session.id,
                        session_id=db_session.session_id,
                        user_id=db_session.user_id,
                        created_at=db_session.created_at,
                        updated_at=db_session.updated_at,
                        title=db_session.title,
                        metadata=db_session.metadata,
                        message_count=count,
                    )
                )

            return session_responses

    async def update_session_title(self, session_id: str, title: str):
        """Update session title (usually auto-generated from first message)"""
        async with self.async_session() as session:
            result = await session.execute(
                select(ChatSession).where(ChatSession.session_id == session_id)
            )
            db_session = result.scalar_one_or_none()

            if db_session:
                db_session.title = title
                await session.commit()

    async def delete_session(self, session_id: str) -> bool:
        """Delete a chat session and all its messages"""
        async with self.async_session() as session:
            result = await session.execute(
                select(ChatSession).where(ChatSession.session_id == session_id)
            )
            db_session = result.scalar_one_or_none()

            if db_session:
                await session.delete(db_session)
                await session.commit()
                logger.info(f"Deleted session: {session_id}")
                return True

            return False

    # Message Management
    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        file_path: Optional[str] = None,
        file_type: Optional[str] = None,
        file_name: Optional[str] = None,
        intent: Optional[str] = None,
        output_files: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        vector: Optional[List[float]] = None,
    ) -> ChatMessageResponse:
        """Add a message to the chat history"""
        message_id = str(uuid.uuid4())

        async with self.async_session() as session:
            # Ensure session exists
            result = await session.execute(
                select(ChatSession).where(ChatSession.session_id == session_id)
            )
            db_session = result.scalar_one_or_none()

            if not db_session:
                raise ValueError(f"Session not found: {session_id}")

            # Create message
            db_message = ChatMessage(
                message_id=message_id,
                session_id=session_id,
                role=role,
                content=content,
                file_path=file_path,
                file_type=file_type,
                file_name=file_name,
                intent=intent,
                output_files=output_files,
                metadata=metadata or {},
            )

            session.add(db_message)

            # Auto-generate title from first user message
            if role == "user" and not db_session.title or db_session.title == "New Chat":
                title = content[:50] + "..." if len(content) > 50 else content
                db_session.title = title

            await session.commit()
            await session.refresh(db_message)

            # Store in LanceDB for vector search (if vector provided)
            if vector:
                try:
                    self._add_to_vector_store(
                        message_id=message_id,
                        session_id=session_id,
                        role=role,
                        content=content,
                        vector=vector,
                        intent=intent,
                        file_type=file_type,
                        metadata=metadata,
                    )
                except Exception as e:
                    logger.error(f"Failed to add to vector store: {e}")

            return ChatMessageResponse(
                id=db_message.id,
                message_id=db_message.message_id,
                session_id=db_message.session_id,
                role=db_message.role,
                content=db_message.content,
                timestamp=db_message.timestamp,
                file_path=db_message.file_path,
                file_type=db_message.file_type,
                file_name=db_message.file_name,
                intent=db_message.intent,
                processing_time=db_message.processing_time,
                output_files=db_message.output_files,
                metadata=db_message.metadata,
            )

    async def get_messages(
        self,
        session_id: str,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[ChatMessageResponse]:
        """Get messages for a session"""
        async with self.async_session() as session:
            query = (
                select(ChatMessage)
                .where(ChatMessage.session_id == session_id)
                .order_by(ChatMessage.timestamp)
                .offset(offset)
            )

            if limit:
                query = query.limit(limit)

            result = await session.execute(query)
            messages = result.scalars().all()

            return [
                ChatMessageResponse(
                    id=msg.id,
                    message_id=msg.message_id,
                    session_id=msg.session_id,
                    role=msg.role,
                    content=msg.content,
                    timestamp=msg.timestamp,
                    file_path=msg.file_path,
                    file_type=msg.file_type,
                    file_name=msg.file_name,
                    intent=msg.intent,
                    processing_time=msg.processing_time,
                    output_files=msg.output_files,
                    metadata=msg.metadata,
                )
                for msg in messages
            ]

    async def get_session_with_messages(
        self, session_id: str
    ) -> Optional[ChatSessionWithMessages]:
        """Get session with all messages"""
        session_info = await self.get_session(session_id)
        if not session_info:
            return None

        messages = await self.get_messages(session_id)

        return ChatSessionWithMessages(
            id=session_info.id,
            session_id=session_info.session_id,
            user_id=session_info.user_id,
            created_at=session_info.created_at,
            updated_at=session_info.updated_at,
            title=session_info.title,
            metadata=session_info.metadata,
            message_count=len(messages),
            messages=messages,
        )

    # Vector Search (LanceDB)
    def _add_to_vector_store(
        self,
        message_id: str,
        session_id: str,
        role: str,
        content: str,
        vector: List[float],
        intent: Optional[str] = None,
        file_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Add message to LanceDB vector store"""
        try:
            # Create or get table
            if self.vector_table_name not in self.lance_db.table_names():
                # Create new table
                data = [{
                    "message_id": message_id,
                    "session_id": session_id,
                    "role": role,
                    "content": content,
                    "timestamp": datetime.utcnow().isoformat(),
                    "vector": vector,
                    "intent": intent,
                    "file_type": file_type,
                    "metadata": metadata or {},
                }]
                self.lance_db.create_table(self.vector_table_name, data=data)
            else:
                # Add to existing table
                table = self.lance_db.open_table(self.vector_table_name)
                table.add([{
                    "message_id": message_id,
                    "session_id": session_id,
                    "role": role,
                    "content": content,
                    "timestamp": datetime.utcnow().isoformat(),
                    "vector": vector,
                    "intent": intent,
                    "file_type": file_type,
                    "metadata": metadata or {},
                }])

            logger.info(f"Added message {message_id} to vector store")
        except Exception as e:
            logger.error(f"Vector store error: {e}")
            raise

    def search_similar_messages(
        self,
        query_vector: List[float],
        limit: int = 10,
        session_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar messages using vector similarity"""
        try:
            if self.vector_table_name not in self.lance_db.table_names():
                return []

            table = self.lance_db.open_table(self.vector_table_name)
            results = table.search(query_vector).limit(limit)

            # Filter by session if provided
            if session_id:
                results = [r for r in results.to_list() if r.get("session_id") == session_id]
            else:
                results = results.to_list()

            return results
        except Exception as e:
            logger.error(f"Vector search error: {e}")
            return []

    # Cleanup
    async def cleanup_old_sessions(self, days: int = 90) -> int:
        """Delete sessions older than specified days"""
        from datetime import timedelta

        cutoff_date = datetime.utcnow() - timedelta(days=days)

        async with self.async_session() as session:
            result = await session.execute(
                select(ChatSession).where(ChatSession.updated_at < cutoff_date)
            )
            old_sessions = result.scalars().all()

            count = 0
            for old_session in old_sessions:
                await session.delete(old_session)
                count += 1

            await session.commit()
            logger.info(f"Cleaned up {count} old sessions")
            return count
