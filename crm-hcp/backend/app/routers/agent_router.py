"""
Agent Router – AI chat endpoint that invokes the LangGraph agent
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import AgentChatRequest, AgentChatResponse
from app.agents.hcp_agent import run_agent
import uuid

router = APIRouter(prefix="/agent", tags=["AI Agent"])


@router.post("/chat", response_model=AgentChatResponse)
async def agent_chat(payload: AgentChatRequest, db: Session = Depends(get_db)):
    """
    Main AI chat endpoint.
    
    Accepts a user message and full conversation history,
    runs the LangGraph agent, and returns the response
    along with any extracted structured interaction data.
    
    The frontend uses this endpoint for the right-side AI chat panel.
    """
    try:
        result = await run_agent(
            session_id=payload.session_id,
            user_message=payload.message,
            conversation_history=[m.model_dump() for m in payload.conversation_history],
        )

        return AgentChatResponse(
            session_id=payload.session_id,
            response=result["response"],
            extracted_data=result.get("extracted_data"),
            tool_used=result.get("tool_used"),
            interaction_saved=result.get("interaction_saved", False),
            interaction_id=result.get("interaction_id"),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )


@router.get("/new-session")
def new_session():
    """Generate a new session ID for a fresh AI chat conversation."""
    return {"session_id": str(uuid.uuid4())}
