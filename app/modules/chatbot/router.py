from fastapi import APIRouter, Depends

from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_chatbot_service() -> ChatbotService:
    return ChatbotService()


@router.post("/ask", response_model=ChatResponse)
def ask_chatbot(
    payload: ChatRequest,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatResponse:
    return service.ask(payload)