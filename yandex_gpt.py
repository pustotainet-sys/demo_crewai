import os
from typing import Any, Dict, List, Optional

import requests
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage, SystemMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()


class YandexGPTAdapter(BaseChatModel):
    """Адаптер для YandexGPT, совместимый с LangChain BaseChatModel.

    Используется для интеграции Yandex GPT с CrewAI через LangChain.
    """

    api_key: str = ""
    folder_id: str = ""
    model_uri: str = ""
    endpoint: str = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    temperature: float = 0.2
    max_tokens: int = 8192

    def __init__(self, config: Dict[str, Any] = None, **kwargs):
        # Загружаем конфигурацию из переменных окружения
        api_key = os.getenv("YANDEX_API_KEY")
        if not api_key:
            raise ValueError("YANDEX_API_KEY environment variable is not set. Please add it to .env file")

        folder_id = os.getenv("YANDEX_FOLDER_ID")
        if not folder_id:
            raise ValueError("YANDEX_FOLDER_ID environment variable is not set. Please add it to .env file")

        model_uri = f"gpt://{folder_id}/yandexgpt/latest"

        # Используем значения из config, если они переданы
        config = config or {}
        yandex_config = config.get("yandexgpt", {})

        temperature = yandex_config.get("temperature", 0.2)
        max_tokens = yandex_config.get("yandex_gpt_max_tokens", 8192)

        super().__init__(
            api_key=api_key,
            folder_id=folder_id,
            model_uri=model_uri,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )

    @property
    def _llm_type(self) -> str:
        """Возвращает тип LLM для идентификации."""
        return "yandex-gpt"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Генерирует ответ от Yandex GPT."""
        # Конвертируем LangChain сообщения в формат Yandex GPT
        yandex_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                yandex_messages.append({"role": "user", "text": msg.content})
            elif isinstance(msg, AIMessage):
                yandex_messages.append({"role": "assistant", "text": msg.content})
            elif isinstance(msg, SystemMessage):
                yandex_messages.append({"role": "system", "text": msg.content})
            else:
                # Для остальных типов используем user роль
                yandex_messages.append({"role": "user", "text": msg.content})

        payload = {
            "modelUri": self.model_uri,
            "completionOptions": {
                "stream": False,
                "temperature": self.temperature,
                "maxTokens": self.max_tokens,
            },
            "messages": yandex_messages,
        }

        headers = {"Authorization": f"Api-Key {self.api_key}", "Content-Type": "application/json"}

        response = requests.post(self.endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()

        # Валидация структуры ответа
        if "result" not in result:
            raise ValueError(f"Unexpected API response format: missing 'result' key. Response: {result}")

        if "alternatives" not in result["result"] or not result["result"]["alternatives"]:
            raise ValueError(f"Unexpected API response format: missing or empty 'alternatives'. Response: {result}")

        if "message" not in result["result"]["alternatives"][0]:
            raise ValueError(f"Unexpected API response format: missing 'message' in alternative. Response: {result}")

        if "text" not in result["result"]["alternatives"][0]["message"]:
            raise ValueError(f"Unexpected API response format: missing 'text' in message. Response: {result}")

        text_response = result["result"]["alternatives"][0]["message"]["text"]

        # Создаем ChatResult в формате LangChain
        message = AIMessage(content=text_response)
        generation = ChatGeneration(message=message)
        return ChatResult(generations=[generation])
