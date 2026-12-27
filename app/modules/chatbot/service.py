from app.modules.chatbot.client import ChatbotClient
from app.modules.chatbot.schemas import ChatRequest, ChatResponse

SYSTEM_CONTEXT = (
    "Tu es l'assistant support de ParcelFlow. "
    "Réponds brièvement et clairement sur les statuts (créé, collecté, en stock, en transit, livré), "
    "les zones, les délais et le suivi de colis."
)


class ChatbotService:
    def __init__(self, client: ChatbotClient | None = None) -> None:
        self.client = client or ChatbotClient()

    def ask(self, data: ChatRequest) -> ChatResponse:
        colis_info = f" Colis ID: {data.colis_id}." if data.colis_id else ""
        prompt = f"{SYSTEM_CONTEXT}{colis_info}\nQuestion: {data.message}"
        reply = self.client.generate(prompt)
        return ChatResponse(reply=reply, model=self.client.model)