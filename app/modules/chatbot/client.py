import httpx

from app.core.config import settings
from app.core.exceptions import BadRequestException


class ChatbotClient:
    def __init__(self) -> None:
        self.base_url = settings.chatbot_api_url
        self.api_key = settings.chatbot_api_key
        self.model = settings.chatbot_model
        self.timeout = settings.chatbot_timeout

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise BadRequestException("CHATBOT_API_KEY manquante pour Groq.")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.base_url,
                    json=payload,
                    headers=headers,
                )
                if response.is_error:
                    raise BadRequestException(
                        f"Groq HTTP {response.status_code}: {response.text}"
                    )
                data = response.json()
        except BadRequestException:
            raise
        except httpx.TimeoutException as exc:
            raise BadRequestException("Le service chatbot a dépassé le délai d'attente.") from exc
        except httpx.HTTPError as exc:
            raise BadRequestException(f"Erreur de communication avec le chatbot : {exc}") from exc

        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            message = choices[0].get("message") or {}
            content = message.get("content")
            if content:
                return content.strip()

        return data.get("response") or data.get("reply") or str(data)