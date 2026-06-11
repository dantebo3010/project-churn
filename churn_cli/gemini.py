from google import genai
import os
import json
import questionary
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("🔑 GEMINI_API_KEY not found.")
    api_key = questionary.password(
        "Enter your Gemini API Key:"
    ).ask()

    if not api_key:
        raise ValueError("Gemini API Key is required.")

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

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=prompt
    )

    text = response.text.strip()
    text = text.replace("```json", "").replace("```", "")

    return json.loads(text)