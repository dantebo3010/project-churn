import questionary
from . import base
from .. import config as cfgmod

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

MODEL = "gpt-4o-mini"


class OpenAIProvider(base.BaseProvider):
    def __init__(self):
        self._client = None

    def get_client(self):
        if OpenAI is None:
            raise ImportError(
                'OpenAI support needs an extra package. Install it with:\n'
                '    pip install "churn-cli[openai]"'
            )
        if self._client is None:
            api_key = cfgmod.get_api_key("openai")
            if not api_key:
                print("🔑 OpenAI API key not found.")
                api_key = questionary.password("Enter your OpenAI API Key:").ask()
                if not api_key:
                    raise ValueError("OpenAI API Key is required.")
                cfgmod.set_api_key("openai", api_key)
                print("💾 API Key stored successfully! You won't have to enter it again.")
            self._client = OpenAI(api_key=api_key)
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
            print(f"\n❌ OpenAI Error: {e}")
            return None