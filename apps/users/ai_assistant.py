import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def get_ai_response(question):
    if not os.getenv("GEMINI_API_KEY"):
        return "The AI assistant is not configured. Please add GEMINI_API_KEY."

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question
    )

    return response.text or "No response was generated."