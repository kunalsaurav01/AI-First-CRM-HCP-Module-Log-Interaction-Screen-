"""
LangGraph AI Agent – HCP Interaction Manager
=============================================
Graph topology:
  START → classify_intent → [tool_node | direct_respond] → extract_data → END

The agent uses a ReAct (Reason + Act) loop:
  1. Receives the user message + conversation history
  2. Classifies the intent (log / edit / query / suggest / analyze)
  3. Calls the appropriate tool
  4. Formats and returns the response with any extracted structured data
"""
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated, List, Optional
import operator
import json
import os
from dotenv import load_dotenv

from app.tools.hcp_tools import ALL_TOOLS

load_dotenv()

# ─────────────────────────── Agent State Definition ──────────────────────────

class AgentState(TypedDict):
    """State that flows through the LangGraph graph nodes."""
    messages: Annotated[List, operator.add]      # Full conversation history
    session_id: str                               # Unique session identifier
    extracted_data: Optional[dict]                # Structured data extracted by LLM
    tool_used: Optional[str]                      # Which tool was invoked
    interaction_saved: bool                       # Whether an interaction was saved
    interaction_id: Optional[int]                 # ID if an interaction was saved
    final_response: Optional[str]                 # Agent's final text response


# ──────────────────────────── LLM Initialization ─────────────────────────────

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Primary model: gemma2-9b-it as specified in the assignment
# Fallback: llama-3.3-70b-versatile for complex context
llm_primary = ChatGroq(
    model="gemma2-9b-it",
    temperature=0.1,
    api_key=GROQ_API_KEY,
)

llm_context = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.2,
    api_key=GROQ_API_KEY,
)

# Bind tools to the primary LLM
llm_with_tools = llm_primary.bind_tools(ALL_TOOLS)


# ─────────────────────────── System Prompt ───────────────────────────────────

SYSTEM_PROMPT = """You are an AI assistant embedded in a Life Sciences CRM system.
Your role is to help pharmaceutical field representatives log and manage their 
interactions with Healthcare Professionals (HCPs).

You have access to the following tools:
1. log_interaction      – Log a new HCP interaction with full details
2. edit_interaction     – Modify a previously logged interaction
3. get_hcp_history      – Retrieve past interactions for an HCP
4. suggest_followups    – Generate next-best-action recommendations
5. analyze_sentiment    – Analyze HCP sentiment from interaction text

When a user describes an interaction (e.g., "I met Dr. Smith today and discussed..."),
you should:
1. Extract all relevant information (HCP name, date, topics, outcomes, sentiment)
2. Generate a concise AI summary of the interaction
3. Call the log_interaction tool to save it
4. Suggest intelligent follow-up actions

When responding:
- Be concise, professional, and helpful
- Always confirm what data was captured
- Proactively suggest follow-ups based on the interaction
- If information is missing, ask clarifying questions

For entity extraction, identify:
- HCP name → map to hcp_id
- Interaction type (meeting/call/email/conference/virtual)
- Date and time
- Topics discussed
- Products mentioned
- HCP sentiment signals
- Outcomes and agreements
- Materials or samples mentioned
"""


# ─────────────────────────────── Graph Nodes ─────────────────────────────────

def agent_node(state: AgentState) -> AgentState:
    """
    Core agent node: sends messages to the LLM and decides whether to call a tool.
    This is the ReAct reasoning step.
    """
    messages = state["messages"]

    # Prepend system prompt if not already present
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)

    return {
        **state,
        "messages": [response],
        "tool_used": response.tool_calls[0]["name"] if response.tool_calls else None,
    }


def extract_data_node(state: AgentState) -> AgentState:
    """
    Post-processing node: uses llama-3.3-70b to extract structured data
    from the conversation for pre-filling the form or confirming what was logged.
    """
    messages = state["messages"]

    # Build extraction prompt
    conversation_text = "\n".join([
        f"{m.type}: {m.content}" for m in messages
        if hasattr(m, 'content') and m.content
    ])

    extraction_prompt = f"""
Extract structured interaction data from this conversation. 
Return ONLY valid JSON with these keys (use null if not found):
{{
    "hcp_name": string | null,
    "interaction_type": "meeting"|"call"|"email"|"conference"|"virtual" | null,
    "date": "YYYY-MM-DD" | null,
    "topics_discussed": string | null,
    "sentiment": "positive"|"neutral"|"negative" | null,
    "outcomes": string | null,
    "follow_up_actions": string | null,
    "materials_shared": [string] | [],
    "samples_distributed": [string] | [],
    "ai_summary": string | null,
    "ai_suggested_followups": [string] | []
}}

Conversation:
{conversation_text[:3000]}
"""

    try:
        extraction_response = llm_context.invoke([HumanMessage(content=extraction_prompt)])
        raw = extraction_response.content.strip()

        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        extracted = json.loads(raw.strip())
    except Exception:
        extracted = {}

    return {
        **state,
        "extracted_data": extracted,
    }


def should_continue(state: AgentState) -> str:
    """
    Routing function: decides whether to call a tool or end.
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "extract_data"


# ──────────────────────────── Build the Graph ────────────────────────────────

def build_agent_graph() -> StateGraph:
    """Construct and compile the LangGraph state machine."""

    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))
    graph.add_node("extract_data", extract_data_node)

    # Define edges
    graph.set_entry_point("agent")

    graph.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "extract_data": "extract_data",
        }
    )

    # After tools run, go back to agent for response generation
    graph.add_edge("tools", "agent")

    # After data extraction, end
    graph.add_edge("extract_data", END)

    return graph.compile()


# Singleton compiled graph
_agent_graph = None


def get_agent_graph():
    """Return the compiled agent graph (singleton)."""
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = build_agent_graph()
    return _agent_graph


# ─────────────────────────── Public Interface ────────────────────────────────

async def run_agent(
    session_id: str,
    user_message: str,
    conversation_history: list,
) -> dict:
    """
    Entry point for running the LangGraph agent.
    
    Args:
        session_id: Unique session ID for this conversation
        user_message: The latest user message
        conversation_history: Previous messages in the conversation
    
    Returns:
        dict with response text, extracted_data, tool_used, etc.
    """
    graph = get_agent_graph()

    # Build message list from history
    messages = []
    for msg in conversation_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    # Add current user message
    messages.append(HumanMessage(content=user_message))

    initial_state: AgentState = {
        "messages": messages,
        "session_id": session_id,
        "extracted_data": None,
        "tool_used": None,
        "interaction_saved": False,
        "interaction_id": None,
        "final_response": None,
    }

    # Run the graph
    final_state = await graph.ainvoke(initial_state)

    # Extract the final AI response text
    final_messages = final_state["messages"]
    response_text = ""
    for msg in reversed(final_messages):
        if hasattr(msg, 'content') and msg.content and not hasattr(msg, 'tool_calls'):
            response_text = msg.content
            break

    if not response_text:
        response_text = "I've processed your request. Is there anything else you'd like to add?"

    return {
        "response": response_text,
        "extracted_data": final_state.get("extracted_data"),
        "tool_used": final_state.get("tool_used"),
        "interaction_saved": final_state.get("interaction_saved", False),
        "interaction_id": final_state.get("interaction_id"),
    }
