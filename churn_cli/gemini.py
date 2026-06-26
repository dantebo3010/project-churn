from google import genai
from google.genai import errors
import os
import json
import pathlib
import questionary
from dotenv import load_dotenv

load_dotenv()

# --- PERSISTENT KEY STORAGE LOGIC ---
# Creates a cross-platform hidden config path in the user home directory (~/.churn/config.json)
CONFIG_DIR = pathlib.Path.home() / ".churn"
CONFIG_FILE = CONFIG_DIR / "config.json"

def get_stored_api_key() -> str:
    """Retrieves the API key from environment variables or global local storage."""
    # Priority 1: Check environment variable (.env or system env)
    if os.getenv("GEMINI_API_KEY"):
        return os.getenv("GEMINI_API_KEY")
        
    # Priority 2: Check global local configuration file
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config_data = json.load(f)
                return config_data.get("GEMINI_API_KEY", "")
        except Exception:
            pass
    return ""

def store_api_key(key: str):
    """Saves the API key securely to global disk storage for future executions."""
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"GEMINI_API_KEY": key}, f, indent=4)
        print("💾 API Key stored successfully! You won't have to enter it again.")
    except Exception as e:
        print(f"⚠️  Could not save API key globally: {e}")

# Fetch key automatically on script initialization
api_key = get_stored_api_key()

if not api_key:
    print("🔑 GEMINI_API_KEY not found in environment or local storage.")
    api_key = questionary.password(
        "Enter your Gemini API Key:"
    ).ask()

    if not api_key:
        raise ValueError("Gemini API Key is required.")
    
    # Persist the newly collected key to the user's system profile
    store_api_key(api_key)

client = genai.Client(api_key=api_key)


def generate(code: str, level: str) -> dict:
    prompt = f"""
You are a senior software engineer conducting a technical interview.
Analyze this codebase and generate 10 interview questions with answers
for a {level} level developer ({"0-1 yr" if level == "fresher" else "1-3 yr" if level == "mid" else "3-5 yr"} experience).

Return ONLY valid JSON. No explanation. No markdown.

Format:
{{"{level}": [{{"question": "...", "answer": "..."}}]}}

Codebase:
{code}
"""
    primary_model = "gemini-flash-latest"
    fallback_model = "gemini-2.5-flash" # Lightweight, high-availability fallback target

    try:
        # Execution attempt via your standard primary configuration
        response = client.models.generate_content(
            model=primary_model,
            contents=prompt
        )
    except errors.ServerError as e:
        # Route 503 Overloaded exceptions down to the fallback model pool
        if e.code == 503:
            print(f"\n⚠️  {primary_model} is experiencing high demand. Stepping down to {fallback_model}...")
            try:
                response = client.models.generate_content(
                    model=fallback_model,
                    contents=prompt
                )
            except Exception as fallback_err:
                print(f"\n❌ Both models failed. Fallback error: {fallback_err}")
                print("Exiting gracefully. Please verify your connection status and try again.")
                return {}
        else:
            # Handle non-503 crashes gracefully without printing a massive stack trace
            print(f"\n❌ Server Error encountered: Code {e.code} - {e.message}")
            return {}
    except Exception as general_err:
        print(f"\n❌ Connection Error: {general_err}")
        return {}

    text = response.text.strip()
    text = text.replace("```json", "").replace("```", "")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        print("\n❌ Error: Received malformed JSON format from the model response block.")
        return {}
