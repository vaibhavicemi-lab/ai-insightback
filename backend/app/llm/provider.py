import requests
from openai import OpenAI
from app.config import get_settings
from app.llm.response_parser import extract_json


class LLMUnavailable(RuntimeError):
    pass


class LLMProvider:
    def __init__(self):
        self.settings = get_settings()

    def generate_text(self, prompt: str) -> str:
        provider = self.settings.llm_provider.lower()
        if provider == "openai":
            if not self.settings.openai_api_key:
                raise LLMUnavailable("OPENAI_API_KEY is not configured.")
            client = OpenAI(api_key=self.settings.openai_api_key)
            result = client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            return result.choices[0].message.content or ""
        if provider == "ollama":
            try:
                response = requests.post(
                    f"{self.settings.ollama_base_url.rstrip('/')}/api/generate",
                    json={"model": self.settings.ollama_model, "prompt": prompt, "stream": False},
                    timeout=60,
                )
                response.raise_for_status()
                return response.json().get("response", "")
            except requests.RequestException as exc:
                raise LLMUnavailable(f"Ollama is unavailable: {exc}") from exc
        raise LLMUnavailable(f"Unsupported LLM_PROVIDER '{self.settings.llm_provider}'")

    def generate_json(self, prompt: str) -> dict:
        return extract_json(self.generate_text(prompt))


llm = LLMProvider()
