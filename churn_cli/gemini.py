# gemini.py
from google import genai
from google.genai import errors
import os
import json
import pathlib
import questionary
from dotenv import load_dotenv

load_dotenv()

CONFIG_DIR = pathlib.Path.home() / ".churn"
CONFIG_FILE = CONFIG_DIR / "config.json"

LEVEL_MAP = {"fresher": "0-1 yr", "mid": "1-3 yr", "senior": "3-5 yr"}

def get_stored_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("GEMINI_API_KEY", "")
        except Exception:
            pass
    return ""

def store_api_key(key: str):
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"GEMINI_API_KEY": key}, f, indent=4)
        print("💾 API Key stored successfully! You won't have to enter it again.")
    except Exception as e:
        print(f"⚠️  Could not save API key globally: {e}")

# Lazy init
_client = None

def get_client():
    global _client
    if _client is None:
        api_key = get_stored_api_key()
        if not api_key:
            print("🔑 GEMINI_API_KEY not found in environment or local storage.")
            api_key = questionary.password("Enter your Gemini API Key:").ask()
            if not api_key:
                raise ValueError("Gemini API Key is required.")
            store_api_key(api_key)
        _client = genai.Client(api_key=api_key)
    return _client

def generate(code: str, level: str, n: int = 10) -> dict:
    exp = LEVEL_MAP.get(level, "1-3 yr")
    prompt = f"""
You are a senior software engineer conducting a technical interview.
Analyze this codebase and generate {n} interview questions with answers
for a {level} level developer ({exp} experience).
Return ONLY valid JSON. No explanation. No markdown.
Format:
{{"{level}": [{{"question": "...", "answer": "..."}}]}}
Codebase:
{code}
"""
    primary_model = "gemini-flash-latest"
    fallback_model = "gemini-2.5-flash"

    client = get_client()

    try:
        response = client.models.generate_content(model=primary_model, contents=prompt)
    except errors.ServerError as e:
        if e.code == 503:
            print(f"\n⚠️  {primary_model} is experiencing high demand. Stepping down to {fallback_model}...")
            try:
                response = client.models.generate_content(model=fallback_model, contents=prompt)
            except Exception as fallback_err:
                print(f"\n❌ Both models failed. Fallback error: {fallback_err}")
                return {}
        else:
            print(f"\n❌ Server Error: Code {e.code} - {e.message}")
            return {}
    except Exception as general_err:
        print(f"\n❌ Connection Error: {general_err}")
        return {}

    text = response.text.strip().replace("```json", "").replace("```", "")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        print("\n❌ Error: Malformed JSON from model.")
        return {}