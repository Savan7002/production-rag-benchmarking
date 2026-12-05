import httpx
import os


class OllamaGenerator:
    def __init__(self, model_name: str = "llama3.2:1b", base_url: str | None = None):
        self.model_name = model_name
        self.base_url = (
                base_url
                or os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        )
        )

    async def generate(self, prompt: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model_name,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are a technical support assistant. "
                                "Answer only from the provided context."
                            ),
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0
                    }
                },
                timeout=60.0,
            )

            response.raise_for_status()

            data = response.json()

            return data["message"]["content"]
