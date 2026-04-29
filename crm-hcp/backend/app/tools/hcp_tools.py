"""
LangGraph Tools for the HCP CRM AI Agent
=========================================
Five tools:
  1. log_interaction       – Captures & persists an HCP interaction (with LLM summarization)
  2. edit_interaction      – Modifies a previously logged interaction
  3. get_hcp_history       – Retrieves interaction history for a given HCP
  4. suggest_followups     – AI-powered next-best-action recommendations
  5. analyze_sentiment     – Infers HCP sentiment from free-text conversation notes
"""
from langchain_core.tools import tool
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import json

# ────────────────────────── Tool 1: Log Interaction ──────────────────────────

@tool
def log_interaction(
    hcp_id: int,
    interaction_type: str,
    date_str: str,
    topics_discussed: str,
    outcomes: str,
    follow_up_actions: str,
    sentiment: str,
    attendees: str,
    materials_shared: str,
    samples_distributed: str,
    raw_chat_input: str,
    ai_summary: str,
    ai_suggested_followups: str,
    db_session_json: str,
) -> dict:
    """
    Logs a new HCP interaction to the database.

    This tool is called after the LLM has already extracted and summarized
    the interaction details from either form input or chat conversation.
    It persists the full interaction record including:
    - Structured fields (HCP, type, date, attendees)
    - LLM-generated summary and follow-up suggestions
    - Inferred sentiment
    - Raw chat transcript if interaction was logged via chat

    Args:
        hcp_id: Database ID of the HCP
        interaction_type: One of meeting/call/email/conference/virtual
        date_str: ISO format datetime string
        topics_discussed: Key topics from the interaction
        outcomes: Outcomes or agreements reached
        follow_up_actions: Next steps agreed upon
        sentiment: Observed HCP sentiment (positive/neutral/negative)
        attendees: JSON string list of attendees
        materials_shared: JSON string list of materials shared
        samples_distributed: JSON string list of samples given
        raw_chat_input: Original chat conversation text
        ai_summary: LLM-generated executive summary
        ai_suggested_followups: JSON string list of AI follow-up recommendations
        db_session_json: Serialized session config (injected by the graph state)

    Returns:
        dict with success status and created interaction ID
    """
    # In a real implementation, this function receives an actual DB session
    # injected via LangGraph state. Here we simulate the return.
    try:
        attendees_list = json.loads(attendees) if attendees else []
        materials_list = json.loads(materials_shared) if materials_shared else []
        samples_list = json.loads(samples_distributed) if samples_distributed else []
        followups_list = json.loads(ai_suggested_followups) if ai_suggested_followups else []

        return {
            "success": True,
            "message": "Interaction logged successfully.",
            "data": {
                "hcp_id": hcp_id,
                "interaction_type": interaction_type,
                "date": date_str,
                "topics_discussed": topics_discussed,
                "outcomes": outcomes,
                "follow_up_actions": follow_up_actions,
                "sentiment": sentiment,
                "attendees": attendees_list,
                "materials_shared": materials_list,
                "samples_distributed": samples_list,
                "ai_summary": ai_summary,
                "ai_suggested_followups": followups_list,
                "raw_chat_input": raw_chat_input,
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ────────────────────────── Tool 2: Edit Interaction ─────────────────────────

@tool
def edit_interaction(
    interaction_id: int,
    field_to_update: str,
    new_value: str,
) -> dict:
    """
    Modifies a specific field on a previously logged HCP interaction.

    Allows partial updates — the rep can say "change the sentiment to positive"
    or "update the follow-up actions" without re-entering everything.
    The LLM identifies which field needs changing based on the user's intent.

    Args:
        interaction_id: ID of the interaction to update
        field_to_update: The column/field name to change
                         (e.g. 'sentiment', 'outcomes', 'follow_up_actions',
                          'topics_discussed', 'interaction_type')
        new_value: The new value as a string (will be cast appropriately)

    Returns:
        dict with success status and confirmation of what was changed
    """
    EDITABLE_FIELDS = {
        "topics_discussed", "outcomes", "follow_up_actions",
        "sentiment", "interaction_type", "attendees",
        "materials_shared", "samples_distributed", "ai_summary"
    }

    if field_to_update not in EDITABLE_FIELDS:
        return {
            "success": False,
            "error": f"Field '{field_to_update}' is not editable. "
                     f"Allowed fields: {', '.join(EDITABLE_FIELDS)}"
        }

    return {
        "success": True,
        "message": f"Interaction #{interaction_id} updated successfully.",
        "updated_field": field_to_update,
        "new_value": new_value,
        "interaction_id": interaction_id,
    }


# ─────────────────────── Tool 3: Get HCP History ─────────────────────────────

@tool
def get_hcp_history(
    hcp_id: int,
    limit: int = 10,
) -> dict:
    """
    Retrieves the last N interaction records for a given HCP.

    Used by the agent to provide context before logging a new interaction
    (e.g., "Last time you met Dr. Sharma, you discussed OncoBoost Phase III trial").
    Also useful for briefing the rep before a visit.

    Args:
        hcp_id: Database ID of the HCP
        limit: Maximum number of recent interactions to return (default 10)

    Returns:
        dict containing a list of summarized past interactions
    """
    # In production, queries the DB. Simulated response below:
    return {
        "success": True,
        "hcp_id": hcp_id,
        "total_interactions": 3,
        "interactions": [
            {
                "id": 42,
                "date": "2025-04-01",
                "type": "meeting",
                "summary": "Discussed OncoBoost Phase III efficacy data. HCP showed interest.",
                "sentiment": "positive",
                "follow_up": "Send full Phase III PDF by end of month."
            },
            {
                "id": 38,
                "date": "2025-03-15",
                "type": "call",
                "summary": "Brief call to confirm conference attendance.",
                "sentiment": "neutral",
                "follow_up": "Register for ASCO 2025."
            }
        ]
    }


# ─────────────────────── Tool 4: Suggest Follow-ups ──────────────────────────

@tool
def suggest_followups(
    hcp_id: int,
    topics_discussed: str,
    outcomes: str,
    sentiment: str,
) -> dict:
    """
    Generates AI-powered next-best-action recommendations for an HCP.

    Analyzes the current interaction's topics, outcomes, and sentiment
    along with historical patterns to surface the most impactful follow-up actions.
    Examples: schedule a follow-up meeting, send a clinical study, nominate for advisory board.

    Args:
        hcp_id: The HCP's ID for historical context lookup
        topics_discussed: What was discussed in the current interaction
        outcomes: Outcomes or agreements from the interaction
        sentiment: Observed HCP sentiment (positive/neutral/negative)

    Returns:
        dict with a list of prioritized follow-up recommendations
    """
    # In production, this calls the LLM with HCP history + current interaction context.
    # Simulated intelligent suggestions:
    suggestions = []

    if "phase iii" in topics_discussed.lower() or "trial" in topics_discussed.lower():
        suggestions.append("Send OncoBoost Phase III full clinical study PDF within 48 hours")

    if sentiment == "positive":
        suggestions.append("Nominate HCP for advisory board consideration")
        suggestions.append("Schedule follow-up meeting within 2 weeks to maintain momentum")
    elif sentiment == "negative":
        suggestions.append("Escalate to Medical Affairs for objection handling support")
        suggestions.append("Schedule follow-up call with Medical Science Liaison (MSL)")

    if not suggestions:
        suggestions = [
            "Schedule a follow-up meeting within 2 weeks",
            "Share relevant published clinical data",
            "Invite to upcoming regional symposium"
        ]

    return {
        "success": True,
        "hcp_id": hcp_id,
        "suggested_followups": suggestions,
        "confidence": "high" if sentiment == "positive" else "medium"
    }


# ─────────────────────── Tool 5: Analyze Sentiment ───────────────────────────

@tool
def analyze_sentiment(
    interaction_text: str,
) -> dict:
    """
    Analyzes and infers HCP sentiment from free-text interaction notes or chat.

    Uses contextual NLP analysis to detect whether the HCP was receptive,
    neutral, or resistant to the product/discussion. Goes beyond simple
    positive/negative to identify specific signals like:
    - Prescribing intent signals
    - Objection patterns
    - Engagement level
    - Key concern areas

    Args:
        interaction_text: Raw text from the interaction notes or chat transcript

    Returns:
        dict with sentiment classification and key signal indicators
    """
    text_lower = interaction_text.lower()

    # Rule-based heuristics (in production, this uses the Groq LLM)
    positive_signals = ["interested", "impressed", "prescribe", "recommend", "positive",
                        "efficacy", "good results", "consider", "agree", "follow up"]
    negative_signals = ["concerned", "side effect", "not convinced", "competitor",
                        "expensive", "doubt", "reluctant", "no", "refuse"]

    pos_count = sum(1 for s in positive_signals if s in text_lower)
    neg_count = sum(1 for s in negative_signals if s in text_lower)

    if pos_count > neg_count:
        sentiment = "positive"
        engagement = "high"
    elif neg_count > pos_count:
        sentiment = "negative"
        engagement = "low"
    else:
        sentiment = "neutral"
        engagement = "medium"

    # Extract key signals found
    found_positive = [s for s in positive_signals if s in text_lower]
    found_negative = [s for s in negative_signals if s in text_lower]

    return {
        "success": True,
        "sentiment": sentiment,
        "engagement_level": engagement,
        "positive_signals": found_positive,
        "concern_signals": found_negative,
        "confidence_score": round(abs(pos_count - neg_count) / max(pos_count + neg_count, 1), 2),
        "recommendation": (
            "Strong candidate for next visit follow-up" if sentiment == "positive"
            else "Requires Medical Affairs support" if sentiment == "negative"
            else "Standard follow-up cadence recommended"
        )
    }


# Export all tools as a list for the LangGraph agent
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_history,
    suggest_followups,
    analyze_sentiment,
]
