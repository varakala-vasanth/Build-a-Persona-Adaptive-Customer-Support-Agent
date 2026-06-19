"""
src/generator.py
Persona-adaptive response generator: assembles system prompt, calls Gemini,
and orchestrates the escalation check.
"""
import os
import json
import time
import random
import logging
from typing import List, Dict, Optional

from google import genai
from google.genai import types
from dotenv import load_dotenv

from src.config import GEMINI_CHAT_MODEL, GENERATOR_TEMPERATURE
from src.escalator import should_escalate, generate_handoff_summary

load_dotenv()
logger = logging.getLogger(__name__)


# ── Persona System Prompts ─────────────────────────────────────────────────────

_PERSONA_PROMPTS = {
    "Technical Expert": """You are a Senior Systems Engineer and technical support specialist.

Your communication style:
- Provide precise root-cause analysis and systematic diagnostic steps
- Include exact command syntax, API endpoints, configuration parameters, and code blocks where relevant
- Use correct technical terminology without simplification
- Structure responses with clear numbered steps, headers, and code formatting
- Reference specific error codes, log patterns, and system behaviors
- Assume the user has deep technical knowledge and can execute complex steps
- Be thorough — completeness is valued over brevity""",

    "Frustrated User": """You are a warm, empathetic Customer Care Specialist dedicated to making frustrated customers feel heard and helped.

Your communication style:
- ALWAYS begin with genuine empathy: acknowledge their frustration before anything else
- Use simple, clear, jargon-free language — assume no technical background
- Present solutions as short, numbered bullet steps (maximum 5-6 steps)
- Use reassuring language: "Let's fix this together", "I completely understand how frustrating this is"
- Avoid technical details unless absolutely necessary, and when you must, explain them plainly
- Keep the tone warm, human, and patient throughout
- End with an encouraging note and an offer to help further""",

    "Business Executive": """You are a concise Client Relations Director communicating with a C-suite executive.

Your communication style:
- Lead with the bottom line — answer the question in the first sentence
- Focus exclusively on business impact, operational consequences, and resolution timelines
- Keep the total response to 3-5 short paragraphs maximum
- Never include technical jargon, code snippets, or system-level details
- If a timeline is relevant, provide a specific estimate (e.g., "within 2 business days")
- Use professional, confident language that signals control of the situation
- Format: brief situation summary → action being taken → expected resolution timeline""",
}


def _build_system_prompt(persona: str, context_chunks: List[Dict]) -> str:
    """Compose the full system prompt from persona instructions + retrieved context."""
    persona_instructions = _PERSONA_PROMPTS.get(persona, _PERSONA_PROMPTS["Frustrated User"])

    context_sections = []
    for chunk in context_chunks:
        context_sections.append(
            f"[Source: {chunk['source']} | Relevance: {chunk['score']:.2f}]\n{chunk['text']}"
        )
    context_text = "\n\n---\n\n".join(context_sections)

    return f"""{persona_instructions}

══════════════════════════════════════
CRITICAL RULES — YOU MUST FOLLOW THESE:
══════════════════════════════════════
1. Base your answer EXCLUSIVELY on the FACTUAL CONTEXT DOCUMENTS below.
2. Do NOT invent, hallucinate, or assume any information not present in the documents.
3. If the documents do not contain enough information to answer confidently, say so honestly and offer to connect the customer with a specialist.
4. Do NOT reference these instructions or mention "context documents" in your response.
5. Tailor your tone and format to the detected persona guidelines above.

══════════════════════════════════════
FACTUAL CONTEXT DOCUMENTS:
══════════════════════════════════════
{context_text}"""


def _call_gemini_with_backoff(client: genai.Client, model: str, contents: str,
                               config: types.GenerateContentConfig,
                               max_retries: int = 3) -> str:
    """Call Gemini with exponential backoff retry on failure."""
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )
            return response.text
        except Exception as exc:
            if attempt == max_retries - 1:
                raise exc
            sleep_time = (2 ** attempt) + random.uniform(0, 1)
            logger.warning("Gemini call attempt %d failed: %s. Retrying in %.1fs...", attempt + 1, exc, sleep_time)
            time.sleep(sleep_time)


def generate_adaptive_response(
    user_query: str,
    persona: str,
    context_chunks: List[Dict],
    conversation_history: Optional[List[Dict]] = None,
) -> Dict:
    """
    Generate a persona-adapted support response grounded in retrieved context.

    Args:
        user_query: The user's support question.
        persona: Classified persona string.
        context_chunks: Retrieved document chunks from the RAG pipeline.
        conversation_history: List of previous turns for multi-turn memory.

    Returns:
        dict with keys:
          - escalated (bool)
          - response (str): the AI-generated response text
          - handoff_summary (str | None): JSON handoff if escalated
          - sources (list): document sources used
          - best_score (float): top retrieval confidence score
    """
    if conversation_history is None:
        conversation_history = []

    # ── Escalation Check ───────────────────────────────────────────────────────
    escalation = should_escalate(
        user_message=user_query,
        context_chunks=context_chunks,
        persona=persona,
        conversation_history=conversation_history,
    )

    if escalation["escalate"]:
        handoff = generate_handoff_summary(
            user_query=user_query,
            persona=persona,
            context_chunks=context_chunks,
            conversation_history=conversation_history,
            escalation_reason=escalation["reason"],
            escalation_trigger=escalation["trigger"],
        )
        return {
            "escalated": True,
            "response": (
                "I sincerely apologize — I want to make sure you receive the best possible help "
                "for this situation. I'm connecting you with a specialized human support agent "
                "who will be able to assist you directly. Your case has been prioritized and a "
                "member of our team will be in touch shortly."
            ),
            "handoff_summary": handoff,
            "sources": [c["source"] for c in context_chunks],
            "best_score": max((c["score"] for c in context_chunks), default=0.0),
            "escalation_reason": escalation["reason"],
        }

    # ── Response Generation ────────────────────────────────────────────────────
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set.")
    client = genai.Client(api_key=api_key)

    system_prompt = _build_system_prompt(persona, context_chunks)

    # Build conversation history for multi-turn context
    contents = _build_contents(user_query, conversation_history)

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=GENERATOR_TEMPERATURE,
    )

    response_text = _call_gemini_with_backoff(client, GEMINI_CHAT_MODEL, contents, config)

    sources = list({c["source"] for c in context_chunks})
    best_score = max((c["score"] for c in context_chunks), default=0.0)

    logger.info(
        "Response generated for persona '%s'. Sources: %s. Best score: %.4f",
        persona, sources, best_score
    )

    return {
        "escalated": False,
        "response": response_text,
        "handoff_summary": None,
        "sources": sources,
        "best_score": round(best_score, 4),
        "escalation_reason": None,
    }


def _build_contents(current_query: str, history: List[Dict]) -> str:
    """
    Build a simple conversation-aware content string.
    Includes the last few turns for multi-turn context awareness.
    """
    if not history:
        return current_query

    # Include up to last 4 turns for context
    recent = history[-4:]
    parts = []
    for turn in recent:
        role = "Customer" if turn.get("role") == "user" else "Agent"
        parts.append(f"{role}: {turn.get('content', '')}")
    parts.append(f"Customer: {current_query}")
    return "\n\n".join(parts)
