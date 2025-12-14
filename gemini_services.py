import time
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from app.config import settings

# Configure Gemini
genai.configure(api_key=settings.gemini_api_key)

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    generation_config=GenerationConfig(
        temperature=0.7,
        max_output_tokens=512,
    ),
)


def generate_gemini_reply(prompt: str) -> str:
    """
    Generate AI response from Gemini with retry logic.
    """
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    max_retries = 3
    retry_delay = 30  # seconds

    for attempt in range(1, max_retries + 1):
        try:
            result = model.generate_content(prompt)

            if result and result.text:
                return result.text.strip()

            return "I couldn't generate a response. Please try again."

        except Exception as exc:
            error_message = str(exc).lower()

            if "quota" in error_message and attempt < max_retries:
                print(f"Quota hit. Retrying in {retry_delay}s (attempt {attempt})...")
                time.sleep(retry_delay)
                continue

            print("Gemini Service Error:", exc)
            raise RuntimeError(
                "AI service is temporarily unavailable. Please try again later."
            )

    raise RuntimeError("AI service failed after multiple retries.")
