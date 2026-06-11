from google import genai
import os, json
from dotenv import load_dotenv
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate(code: str) -> dict:
    prompt = f"""
You are a senior software engineer conducting a technical interview.
Analyze this codebase and generate 5 interview questions with answers for 3 levels.
Return ONLY valid JSON. No explanation. No markdown.

Format:
{{"fresher": [{{"question": "...", "answer": "..."}}],
  "mid": [...],
  "senior": [...]}}

Codebase:
{code}
"""
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )
    text = response.text.strip().replace("```json", "").replace("```", "")
    return json.loads(text)