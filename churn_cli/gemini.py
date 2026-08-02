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

PRIMARY_MODEL = "gemini-flash-latest"
FALLBACK_MODEL = "gemini-2.5-flash"

DOC_PROMPTS = {
    "readme": """You are a senior software engineer writing a README.md for this project.
Include: a short one-line description, what it does, setup/install instructions, usage examples,
tech stack, and project/folder structure.
Base everything strictly on the actual code below — do not invent features, flags, or files that
don't exist in the code.
Return ONLY the README content in valid Markdown. No preamble, no explanation, no wrapping code fence
around the whole document.""",

    "prd": """You are a product manager writing a PRD.md for this project, inferred purely from the code.
Include: problem statement, product vision, core features (only what the code actually implements),
tech stack (only libraries/frameworks actually imported or used), and a roadmap section listing any
obvious next steps, TODOs, or unfinished code paths you find.
Do not invent features or roadmap items that have no basis in the code or comments.
Return ONLY the PRD content in valid Markdown. No preamble, no explanation.""",

    "arch": """You are a senior software engineer writing an ARCHITECTURE.md for this project.
Include: the folder/file structure, how data flows through the system end to end, the responsibility
of each key file/module, and any notable design decisions or patterns visible in the code.
Base this strictly on the code provided — do not guess about files or modules that aren't shown.
Return ONLY the ARCHITECTURE content in valid Markdown. No preamble, no explanation.""",
}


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


def _call_model(prompt: str) -> str | None:
    """Shared call path: tries the primary model, falls back to a secondary
    model on a 503, and returns raw response text (or None on failure)."""
    client = get_client()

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
    text = _call_model(prompt)
    if text is None:
        return {}

    text = text.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        print("\n❌ Error: Malformed JSON from model.")
        return {}


def generate_docs(code: str, doc_type: str, project_path: str) -> str:
    """Generate a single doc (readme / prd / arch) as Markdown text."""
    instruction = DOC_PROMPTS.get(doc_type)
    if not instruction:
        raise ValueError(f"Unknown doc type: {doc_type}")

    project_name = os.path.basename(os.path.abspath(project_path.rstrip("/\\")))
    prompt = f"""{instruction}

Project name: {project_name}

Codebase:
{code}
"""
    text = _call_model(prompt)
    if text is None:
        return f"# {doc_type.upper()}\n\n_Generation failed — see terminal output above for details._"

    # strip a wrapping code fence if the model added one anyway
    if text.startswith("```"):
        parts = text.split("\n", 1)
        text = parts[1] if len(parts) > 1 else ""
        if text.endswith("```"):
            text = text.rsplit("```", 1)[0]

    return text.strip()