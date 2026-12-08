from sqlalchemy import BigInteger, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

class Shark(Base):
    __tablename__ = "api_sharks"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )
    name: Mapped[str] = mapped_column(String(100))
    species: Mapped[str] = mapped_column(String(100))
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)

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