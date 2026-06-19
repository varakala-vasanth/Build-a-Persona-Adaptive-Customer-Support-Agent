"""
src/classifier.py
Persona classification using Gemini with structured JSON output.
Classifies messages into: Technical Expert | Frustrated User | Business Executive
"""
import os
import json
import time
import random
import logging

from google import genai
from google.genai import types
from dotenv import load_dotenv

from src.config import GEMINI_CHAT_MODEL, CLASSIFIER_TEMPERATURE

load_dotenv()
logger = logging.getLogger(__name__)


# ── System Prompt ──────────────────────────────────────────────────────────────
_SYSTEM_INSTRUCTION = """You are an advanced NLP classification engine specialized in customer support.

Your task is to analyze the incoming support message and classify it into EXACTLY ONE of the three customer personas below, based on vocabulary, tone, sentiment, and intent:

1. "Technical Expert":
   - Uses technical jargon, acronyms, or product-specific terminology
   - Asks about APIs, code, configurations, error codes, logs, SDKs, or system architecture
   - Expects detailed, precise, technical answers
   - Examples: "401 Unauthorized on bearer token", "SAML assertion failed", "rate limit exceeded"

2. "Frustrated User":
   - Uses emotional or urgent language (exclamation marks, all caps, repetition)
   - Expresses dissatisfaction, impatience, or desperation
   - May mention time spent struggling or repeat the same complaint
   - Examples: "NOTHING is working!", "I've tried everything!", "This is completely broken!"

3. "Business Executive":
   - Focuses on business impact, ROI, timelines, or operational consequences
   - Prefers brevity and outcome-focused communication
   - Avoids technical details; interested in resolution ETAs and business risk
   - Examples: "How does this affect our operations?", "When will billing disputes be resolved?"

Return a JSON object with these exact fields:
- "persona": one of ["Technical Expert", "Frustrated User", "Business Executive"]
- "confidence": a float from 0.0 to 1.0 indicating classification confidence
- "reasoning": a brief 1-2 sentence explanation of why you chose this persona
"""

# ── Response Schema ────────────────────────────────────────────────────────────
_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "persona": {
            "type": "STRING",
            "enum": ["Technical Expert", "Frustrated User", "Business Executive"],
        },
        "confidence": {"type": "NUMBER"},
        "reasoning": {"type": "STRING"},
    },
    "required": ["persona", "confidence", "reasoning"],
}


def _get_client() -> genai.Client:
    """Initialize and return the Gemini client."""
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    return genai.Client(api_key=api_key)


def classify_customer_persona(user_message: str, max_retries: int = 3) -> dict:
    """
    Classify the user's message into a customer persona.

    Args:
        user_message: The raw customer support message.
        max_retries: Number of retry attempts on API failure.

    Returns:
        dict with keys: persona (str), confidence (float), reasoning (str)
    """
    client = _get_client()

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=GEMINI_CHAT_MODEL,
                contents=user_message,
                config=types.GenerateContentConfig(
                    system_instruction=_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=_RESPONSE_SCHEMA,
                    temperature=CLASSIFIER_TEMPERATURE,
                ),
            )
            result = json.loads(response.text)
            logger.info(
                "Classified persona: %s (confidence: %.2f)",
                result.get("persona"),
                result.get("confidence", 0),
            )
            return result

        except Exception as exc:
            if attempt == max_retries - 1:
                logger.error("Persona classification failed after %d retries: %s", max_retries, exc)
                # Graceful fallback — don't crash the app
                return {
                    "persona": "Frustrated User",
                    "confidence": 0.0,
                    "reasoning": f"Classification failed due to API error: {exc}",
                }
            sleep_time = (2 ** attempt) + random.uniform(0, 1)
            logger.warning("Classification attempt %d failed, retrying in %.1fs...", attempt + 1, sleep_time)
            time.sleep(sleep_time)


# ── Standalone test ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_cases = [
        "Our production API key stopped working with a 401 Unauthorized block. Check our OAuth token flow.",
        "I've been waiting for an HOUR and NOTHING is loading! This is completely unacceptable!!!",
        "What is the business impact of this billing dispute, and when can we expect resolution?",
    ]
    for msg in test_cases:
        print(f"\nMessage: {msg[:60]}...")
        result = classify_customer_persona(msg)
        print(json.dumps(result, indent=2))
