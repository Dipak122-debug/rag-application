from fastapi import APIRouter

from models.chat_request import ChatRequest
from services.rag_service import RagService

router = APIRouter(tags=["Chat"])

rag_service = RagService()


@router.post("/chat")
def chat(request: ChatRequest):

    return rag_service.ask(request.question)