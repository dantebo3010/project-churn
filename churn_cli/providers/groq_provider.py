import questionary
from . import base
from .. import config as cfgmod

try:
    from groq import Groq
except ImportError:
    Groq = None

MODEL = "llama-3.3-70b-versatile"


class GroqProvider(base.BaseProvider):
    def __init__(self):
        self._client = None

    def get_client(self):
        if Groq is None:
            raise ImportError(
                'Groq support needs an extra package. Install it with:\n'
                '    pip install "churn-cli[groq]"'
            )
        if self._client is None:
            api_key = cfgmod.get_api_key("groq")
            if not api_key:
                print("🔑 Groq API key not found.")
                api_key = questionary.password("Enter your Groq API Key:").ask()
                if not api_key:
                    raise ValueError("Groq API Key is required.")
                cfgmod.set_api_key("groq", api_key)
                print("💾 API Key stored successfully! You won't have to enter it again.")
            self._client = Groq(api_key=api_key)
        return self._client

    def call_model(self, prompt: str) -> str | None:
        try:
            client = self.get_client()
        except ImportError as e:
            print(f"\n❌ {e}")
            return None

        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"\n❌ Groq Error: {e}")
            return None