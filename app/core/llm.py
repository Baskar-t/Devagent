from openai import OpenAI
from app.core.config import OPENAI_API_KEY, OPENAI_MODEL, DEMO_MODE

class LLMClient:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY and not DEMO_MODE else None

    def ask(self, system_prompt: str, user_prompt: str) -> str:
        if not self.client:
            return user_prompt
        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            temperature=0.1,
            messages=[{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': user_prompt}],
        )
        return response.choices[0].message.content or ''
