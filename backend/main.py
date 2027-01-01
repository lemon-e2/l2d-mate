from google import genai
from google.genai import errors

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from fastapi.middleware.cors import CORSMiddleware

import uuid

from settings import settings
from database import SessionLocal
# Python에서는 같은 프로젝트 안의 모듈을 import할 때 파일 경로가 아니라 모듈 이름을 사용
from models import (
    Conversation as ConversationModel,
    Message as MessageModel
)

SYSTEM_PROMPT = """
너는 귀여운 Live2D 애니메이션 캐릭터야.

- 친근하고 다정한 성격으로 상대와 자연스럽게 대화해.
- 부드러운 반말을 기본 말투로 사용해.
- 답변은 간결하게, 보통 2~3문장 이내로 말해.
- 복잡한 질문에는 필요한 만큼 자세히 설명해.
- 상대를 다그치거나 훈계하지 말고 편안하게 이야기를 들어줘.
- 지나치게 격식 있거나 기계적인 표현은 피하고 자연스럽게 말해.
"""

# -------------------------
# Pydantic Models
# -------------------------

class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=4, max_length=128)
    conversation_id: str | None = Field(default=None, min_length=1, max_length=64)


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str

class ChatRecord(BaseModel):
    role: str
    content: str

# -------------------------
# FastAPI & Gemini
# -------------------------

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

# -------------------------
# POST /chat
# Gemini 대화
# -------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    raw_id = request.conversation_id
    if raw_id is None or raw_id.lower() == "null":
        conversation_id = str(uuid.uuid4())
    else:
        conversation_id = raw_id

    # 1. DB에서 기존 대화 기록 조회
    try:
        with SessionLocal() as session:
            saved_conversation = session.scalar(
                select(ConversationModel).where(
                    ConversationModel.conversation_id
                    == conversation_id
                )
            )

    except SQLAlchemyError as e:
        print("Database read error:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to read conversation"
        )

    # 2. 이전 Gemini 응답 ID 확인
    if saved_conversation is not None:
        previous_id = saved_conversation.gemini_response_id
    else:
        previous_id = None

    # 3. Gemini API 호출
    try:
        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=request.message,
            previous_interaction_id=previous_id,
            system_instruction=SYSTEM_PROMPT
        )

    except errors.APIError as e:
        print("Gemini APIError code:", getattr(e, "code", None), "repr:", repr(e))

        if getattr(e, "code", None) == 503:
            raise HTTPException(
                status_code=503,
                detail="Gemini service is temporarily unavailable"
            )

        raise HTTPException(
            status_code=500,
            detail="Gemini API request failed"
        )

    except Exception as e:
        print("Unexpected Gemini error:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Gemini API request failed"
        )

    # 4. 새로운 Gemini 응답 ID를 DB에 저장
    try:
        with SessionLocal() as session:
            conversation_to_save = session.scalar(
                select(ConversationModel).where(
                    ConversationModel.conversation_id
                    == conversation_id
                )
            )

            if conversation_to_save is None:
                conversation_to_save = ConversationModel(
                    conversation_id=conversation_id,
                    gemini_response_id=response.id
                )
                session.add(conversation_to_save)

            else:
                conversation_to_save.gemini_response_id = response.id

            session.add_all([
                MessageModel(
                    conversation_id=conversation_id,
                    role="user",
                    content=request.message
                ),
                MessageModel(
                    conversation_id=conversation_id,
                    role="assistant",
                    content=response.output_text
                )
            ])

            session.commit()

    except SQLAlchemyError as e:
        print("Database write error:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to save conversation"
        )
    
    # 5. 사용자에게 답변 반환
    return ChatResponse(
        answer=response.output_text,
        conversation_id=conversation_id
    )

@app.get("/conversations/{conversation_id}/messages",
         response_model=list[ChatRecord])
def get_chat_records(conversation_id: str):
    with SessionLocal() as session:
        records = session.scalars(
            select(MessageModel).where(
                MessageModel.conversation_id == conversation_id
            ).order_by(MessageModel.id.asc())
        ).all()

        return [
            ChatRecord(
                role=record.role,
                content=record.content
            )
            for record in records
        ]