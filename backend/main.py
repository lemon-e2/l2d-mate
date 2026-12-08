
from google import genai

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select

from settings import settings
from database import SessionLocal
from models import Shark as SharkModel
from models import Conversation as ConversationModel


# -------------------------
# Pydantic Models
# -------------------------

class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=4, max_length=128)
    conversation_id: str = Field(min_length=1, max_length=16)


class ChatResponse(BaseModel):
    answer: str


class SharkCreate(BaseModel):
    name: str
    species: str
    age: int | None = None


class SharkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    species: str
    age: int | None = None


# -------------------------
# FastAPI & Gemini
# -------------------------

app = FastAPI()

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


# -------------------------
# GET /sharks
# 모든 상어 조회
# -------------------------

@app.get("/sharks", response_model=list[SharkResponse])
def get_sharks():

    with SessionLocal() as session:
        sharks = session.scalars(
            select(SharkModel)
        ).all()

        return sharks


# -------------------------
# GET /sharks/{shark_id}
# 특정 상어 조회
# -------------------------

@app.get("/sharks/{shark_id}", response_model=SharkResponse)
def get_shark(shark_id: int):

    with SessionLocal() as session:
        shark = session.get(SharkModel, shark_id)

        if shark is None:
            raise HTTPException(
                status_code=404,
                detail="Shark not found"
            )

        return shark


# -------------------------
# POST /sharks
# 상어 추가
# -------------------------

@app.post("/sharks", response_model=SharkResponse)
def create_shark(request: SharkCreate):

    with SessionLocal() as session:
        new_shark = SharkModel(
            name=request.name,
            species=request.species,
            age=request.age
        )

        session.add(new_shark)
        session.commit()
        session.refresh(new_shark)

        return new_shark


# -------------------------
# PUT /sharks/{shark_id}
# 상어 수정
# -------------------------

@app.put("/sharks/{shark_id}", response_model=SharkResponse)
def update_shark(shark_id: int, request: SharkCreate):

    with SessionLocal() as session:
        shark = session.get(SharkModel, shark_id)

        if shark is None:
            raise HTTPException(
                status_code=404,
                detail="Shark not found"
            )

        shark.name = request.name
        shark.species = request.species
        shark.age = request.age

        session.commit()
        session.refresh(shark)

        return shark


# -------------------------
# DELETE /sharks/{shark_id}
# 상어 삭제
# -------------------------

@app.delete("/sharks/{shark_id}", response_model=SharkResponse)
def delete_shark(shark_id: int):

    with SessionLocal() as session:
        shark = session.get(SharkModel, shark_id)

        if shark is None:
            raise HTTPException(
                status_code=404,
                detail="Shark not found"
            )

        session.delete(shark)
        session.commit()

        return shark


# -------------------------
# POST /chat
# Gemini 대화
# -------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    # 1. DB에서 기존 대화 기록 조회
    with SessionLocal() as session:
        saved_conversation = session.scalar(
            select(ConversationModel).where(
                ConversationModel.conversation_id
                == request.conversation_id
            )
        )

    # 2. 이전 Gemini 응답 ID 확인
    if saved_conversation is not None:
        previous_id = saved_conversation.gemini_response_id
    else:
        previous_id = None

    # 3. Gemini API 호출
    try:
        response = client.interactions.create(
            model="gemini-3.5-flash",
            input=request.message,
            previous_interaction_id=previous_id
        )

    except Exception as e:
        print("Gemini API error:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Gemini API request failed"
        )

    # 4. 새로운 Gemini 응답 ID를 DB에 저장
    with SessionLocal() as session:

        conversation_to_save = session.scalar(
            select(ConversationModel).where(
                ConversationModel.conversation_id
                == request.conversation_id
            )
        )

        if conversation_to_save is None:
            conversation_to_save = ConversationModel(
                conversation_id=request.conversation_id,
                gemini_response_id=response.id
            )

            session.add(conversation_to_save)

        else:
            conversation_to_save.gemini_response_id = response.id

        session.commit()

    # 5. 사용자에게 답변 반환
    return ChatResponse(
        answer=response.output_text
    )
