"""
src/escalator.py
Escalation logic: detects when conversations need human intervention
and generates structured handoff JSON summaries.
"""
import json
import logging
from typing import List, Dict, Optional

from src.config import (
    CONFIDENCE_THRESHOLD,
    FRUSTRATION_TURN_LIMIT,
    SENSITIVE_KEYWORDS,
)

logger = logging.getLogger(__name__)


def check_sensitive_keywords(user_message: str) -> Optional[str]:
    """
    Scan the user message for sensitive keywords that always trigger escalation.
    Returns the matched keyword if found, else None.
    """
    message_lower = user_message.lower()
    for keyword in SENSITIVE_KEYWORDS:
        if keyword in message_lower:
            logger.info("Sensitive keyword detected: '%s'", keyword)
            return keyword
    return None


def check_low_confidence(context_chunks: List[Dict]) -> bool:
    """
    Returns True if retrieval confidence is below the threshold,
    meaning the knowledge base doesn't have a reliable answer.
    """
    if not context_chunks:
        return True
    best_score = max(chunk["score"] for chunk in context_chunks)
    is_low = best_score < CONFIDENCE_THRESHOLD
    if is_low:
        logger.info("Low retrieval confidence: %.4f (threshold: %.2f)", best_score, CONFIDENCE_THRESHOLD)
    return is_low


def check_repeated_frustration(conversation_history: List[Dict]) -> bool:
    """
    Detect if the user has expressed frustration across multiple recent turns.
    Looks at the last N turns for Frustrated User persona classifications.
    """
    if len(conversation_history) < FRUSTRATION_TURN_LIMIT:
        return False

    recent_turns = conversation_history[-FRUSTRATION_TURN_LIMIT:]
    frustrated_count = sum(
        1 for turn in recent_turns
        if turn.get("persona") == "Frustrated User"
    )
    if frustrated_count >= FRUSTRATION_TURN_LIMIT:
        logger.info(
            "Repeated frustration detected: %d/%d recent turns classified as Frustrated User",
            frustrated_count,
            FRUSTRATION_TURN_LIMIT,
        )
        return True
    return False


def should_escalate(
    user_message: str,
    context_chunks: List[Dict],
    persona: str,
    conversation_history: List[Dict],
) -> Dict:
    """
    Evaluate all escalation triggers and return a structured decision.

    Returns:
        dict with keys:
          - escalate (bool): whether to escalate
          - reason (str): human-readable reason for escalation
          - trigger (str): machine-readable trigger type
    """
    # Trigger 1: Sensitive keywords (highest priority)
    keyword = check_sensitive_keywords(user_message)
    if keyword:
        return {
            "escalate": True,
            "reason": f"Message contains a sensitive topic keyword: '{keyword}'. This requires human review.",
            "trigger": "sensitive_keyword",
        }

    # Trigger 2: Empty or low-confidence retrieval
    if check_low_confidence(context_chunks):
        best = max((c["score"] for c in context_chunks), default=0.0)
        return {
            "escalate": True,
            "reason": (
                f"Retrieval confidence too low ({best:.2f} < {CONFIDENCE_THRESHOLD}). "
                "The knowledge base does not contain a reliable answer for this query."
            ),
            "trigger": "low_confidence",
        }

    # Trigger 3: Repeated frustration across conversation turns
    if check_repeated_frustration(conversation_history):
        return {
            "escalate": True,
            "reason": (
                f"User has expressed frustration across {FRUSTRATION_TURN_LIMIT}+ consecutive turns "
                "without resolution. Human intervention recommended."
            ),
            "trigger": "repeated_frustration",
        }

    return {"escalate": False, "reason": "", "trigger": ""}


def generate_handoff_summary(
    user_query: str,
    persona: str,
    context_chunks: List[Dict],
    conversation_history: List[Dict],
    escalation_reason: str,
    escalation_trigger: str,
    attempted_steps: Optional[List[str]] = None,
) -> str:
    """
    Generate a structured JSON handoff summary for the human support agent.

    This document gives the human agent everything they need to pick up
    the conversation without starting from scratch.
    """
    # Summarize the conversation history
    history_summary = []
    for turn in conversation_history[-6:]:  # include last 6 turns max
        history_summary.append({
            "role": turn.get("role", "unknown"),
            "message": turn.get("content", "")[:200],  # truncate long messages
            "persona": turn.get("persona"),
        })

    # Build sources list
    sources_used = list({chunk["source"] for chunk in context_chunks})
    best_score = max((c["score"] for c in context_chunks), default=0.0)

    # Recommend action based on trigger
    recommended_actions = {
        "sensitive_keyword": (
            "Review billing/legal/account records. Verify customer identity before making any account changes. "
            "Obtain written authorization for refunds or account deletions."
        ),
        "low_confidence": (
            "This query falls outside documented support articles. Consult internal knowledge base or "
            "escalate to a senior engineer. Consider adding this topic to the knowledge base."
        ),
        "repeated_frustration": (
            "Customer has been unresolved for multiple turns. Prioritize immediate resolution. "
            "Consider offering a goodwill credit or priority support callback."
        ),
    }
    recommendation = recommended_actions.get(
        escalation_trigger,
        "Review conversation history and coordinate with the appropriate team.",
    )

    handoff_data = {
        "escalation_metadata": {
            "trigger": escalation_trigger,
            "reason": escalation_reason,
            "timestamp": _get_timestamp(),
            "retrieval_confidence": round(best_score, 4),
            "confidence_threshold": CONFIDENCE_THRESHOLD,
        },
        "customer_profile": {
            "detected_persona": persona,
            "issue_summary": user_query[:200] + ("..." if len(user_query) > 200 else ""),
        },
        "knowledge_base_context": {
            "sources_retrieved": sources_used,
            "chunks_found": len(context_chunks),
            "top_retrieval_score": round(best_score, 4),
        },
        "conversation_history": history_summary,
        "attempted_steps": attempted_steps or ["Automated RAG-based response attempted"],
        "recommended_next_steps": recommendation,
        "priority": _determine_priority(escalation_trigger, persona),
    }

    return json.dumps(handoff_data, indent=2)


def _determine_priority(trigger: str, persona: str) -> str:
    """Determine ticket priority based on escalation trigger and persona."""
    if trigger == "sensitive_keyword":
        return "HIGH"
    if trigger == "repeated_frustration":
        return "HIGH"
    if persona == "Business Executive":
        return "MEDIUM-HIGH"
    return "MEDIUM"


def _get_timestamp() -> str:
    """Return current UTC timestamp as ISO string."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()
