from sqlalchemy import (
    BigInteger, String, Text, DateTime,
    ForeignKey, func, Identity
)
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from datetime import datetime

class Conversation(Base):
    __tablename__ = "chat_conversations"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )
    conversation_id: Mapped[str] = mapped_column(
        String(100), unique=True
    )
    gemini_response_id: Mapped[str] = mapped_column(
        String(255)
    )

class Message(Base):
    __tablename__= "chat_messages"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    conversation_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("chat_conversations.conversation_id")
    )
    role: Mapped[str] = mapped_column(
        String(20)
    )
    content: Mapped[str] = mapped_column(
        Text
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )