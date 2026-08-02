import questionary
from google import genai
from google.genai import errors
from . import base
from .. import config as cfgmod

PRIMARY_MODEL = "gemini-flash-latest"
FALLBACK_MODEL = "gemini-2.5-flash"


class GeminiProvider(base.BaseProvider):
    def __init__(self):
        self._client = None

    def get_client(self):
        if self._client is None:
            api_key = cfgmod.get_api_key("gemini")
            if not api_key:
                print("🔑 Gemini API key not found.")
                api_key = questionary.password("Enter your Gemini API Key:").ask()
                if not api_key:
                    raise ValueError("Gemini API Key is required.")
                cfgmod.set_api_key("gemini", api_key)
                print("💾 API Key stored successfully! You won't have to enter it again.")
            self._client = genai.Client(api_key=api_key)
        return self._client

    def call_model(self, prompt: str) -> str | None:
        client = self.get_client()

        try:
            response = client.models.generate_content(model=PRIMARY_MODEL, contents=prompt)
        except errors.ServerError as e:
            if e.code == 503:
                print(f"\n⚠️  {PRIMARY_MODEL} is experiencing high demand. Stepping down to {FALLBACK_MODEL}...")
                try:
                    response = client.models.generate_content(model=FALLBACK_MODEL, contents=prompt)
                except Exception as fallback_err:
                    print(f"\n❌ Both models failed. Fallback error: {fallback_err}")
                    return None
            else:
                print(f"\n❌ Server Error: Code {e.code} - {e.message}")
                return None
        except Exception as general_err:
            print(f"\n❌ Connection Error: {general_err}")
            return None

        return response.text.strip()