import os
from typing import Optional

try:
    import openai
except ImportError:
    openai = None


class OpenAIClient:
    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.model = model
        self.api_key = os.environ.get("YOUR_OPENAI_API_KEY_ENV_VAR", "")
        self.enabled = openai is not None and bool(self.api_key)

        if self.enabled:
            openai.api_key = self.api_key

    def generate_response(self, prompt: str, max_tokens: int = 250, temperature: float = 0.7) -> Optional[str]:
        if not self.enabled:
            return None

        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful pet care assistant that provides safe, practical pet care planning advice."
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return None
