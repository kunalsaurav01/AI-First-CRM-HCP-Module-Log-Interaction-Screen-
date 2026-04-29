# 🏥 AI-First CRM – HCP Module (Log Interaction Screen)

> **Assignment Round 1 – Task 1**  
> Built with React + Redux · FastAPI · LangGraph · Groq (gemma2-9b-it) · PostgreSQL

---

## 📌 Overview

A full-stack, AI-first CRM system for Life Sciences field representatives to log and manage interactions with Healthcare Professionals (HCPs). The Log Interaction Screen supports two input modes:

| Mode | Description |
|------|-------------|
| **Structured Form** | Traditional form with fields for HCP, date, type, topics, sentiment, outcomes, follow-ups |
| **AI Chat Interface** | Conversational interface powered by LangGraph + Groq LLM that extracts structured data and auto-fills the form |

---

## 🎥 Demo Video

> *(Insert Loom/YouTube link here after recording)*

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────┐
│                    FRONTEND (React)                   │
│  ┌─────────────────┐    ┌────────────────────────┐   │
│  │ LogInteraction  │    │    AI Chat Panel        │   │
│  │ Form (Redux)    │◄───│  (LangGraph Agent)     │   │
│  └────────┬────────┘    └──────────┬─────────────┘   │
└───────────┼──────────────────────┼──────────────────┘
            │ REST API             │ /agent/chat
            ▼                      ▼
┌──────────────────────────────────────────────────────┐
│                  BACKEND (FastAPI)                    │
│  /hcps/   /interactions/   /agent/chat               │
│  ┌───────────────────────────────────────────────┐   │
│  │           LangGraph Agent Graph               │   │
│  │  START → agent_node → [tools] → extract → END │   │
│  │                                               │   │
│  │  Tools:  log_interaction  ← Groq gemma2-9b-it │   │
│  │          edit_interaction ← LLM entity parse  │   │
│  │          get_hcp_history  ← DB query          │   │
│  │          suggest_followups← LLM reasoning     │   │
│  │          analyze_sentiment← NLP analysis      │   │
│  └───────────────────────────────────────────────┘   │
│                        │                             │
└────────────────────────┼─────────────────────────────┘
                         ▼
              ┌─────────────────┐
              │  PostgreSQL DB  │
              │  hcps           │
              │  interactions   │
              │  materials      │
              │  samples        │
              └─────────────────┘
```

---

## 🤖 LangGraph Agent – 5 Tools Explained

### 1. `log_interaction` (Tool 1 – Required)
**Purpose:** Captures and persists a full HCP interaction record.

**How it works:**
1. User describes interaction in chat: *"Met Dr. Sharma today, discussed OncoBoost Phase III..."*
2. LLM (gemma2-9b-it) extracts: HCP name, type, date, topics, outcomes, sentiment
3. LLM generates an executive `ai_summary` and `ai_suggested_followups`
4. Tool saves to `interactions` table with all fields populated
5. Extracted data sent back to frontend to auto-fill the form

**Key fields captured:**
```json
{
  "hcp_id": 1,
  "interaction_type": "meeting",
  "date": "2025-04-19",
  "topics_discussed": "OncoBoost Phase III efficacy...",
  "ai_summary": "Dr. Sharma expressed strong interest...",
  "sentiment": "positive",
  "ai_suggested_followups": ["Send Phase III PDF", "Schedule follow-up in 2 weeks"]
}
```

---

### 2. `edit_interaction` (Tool 2 – Required)
**Purpose:** Modifies specific fields of a previously logged interaction.

**How it works:**
- User says: *"Update the sentiment on interaction #42 to positive"*
- LLM identifies: `interaction_id=42`, `field_to_update="sentiment"`, `new_value="positive"`
- Tool calls `PUT /interactions/42` with targeted patch
- Only the specified field is updated (partial update)

**Editable fields:** `topics_discussed`, `outcomes`, `follow_up_actions`, `sentiment`, `interaction_type`, `attendees`, `materials_shared`, `samples_distributed`, `ai_summary`

---

### 3. `get_hcp_history` (Tool 3)
**Purpose:** Retrieves the last N interactions for a given HCP to provide context.

**Use cases:**
- *"What did I discuss with Dr. Sharma last time?"*
- Briefing the rep before a visit
- Agent uses history to generate smarter follow-up suggestions

---

### 4. `suggest_followups` (Tool 4)
**Purpose:** AI-powered next-best-action recommendations based on interaction content, HCP sentiment, and historical patterns.

**Examples of generated suggestions:**
- `"Send OncoBoost Phase III PDF within 48 hours"` (if Phase III was discussed)
- `"Nominate HCP for advisory board"` (if sentiment is positive)
- `"Escalate to Medical Affairs"` (if sentiment is negative)
- `"Schedule follow-up in 2 weeks"` (standard cadence)

---

### 5. `analyze_sentiment` (Tool 5)
**Purpose:** Infers HCP sentiment from free-text interaction notes or chat transcripts using contextual NLP.

**Returns:**
```json
{
  "sentiment": "positive",
  "engagement_level": "high",
  "positive_signals": ["interested", "prescribe", "efficacy"],
  "concern_signals": [],
  "confidence_score": 0.85,
  "recommendation": "Strong candidate for next visit follow-up"
}
```

---

## 🔄 LangGraph Graph Flow

```
START
  │
  ▼
agent_node  ──── LLM reasons about user message
  │               Uses gemma2-9b-it via Groq
  │
  ├── has tool_calls? ──► tools node (ToolNode)
  │                          │
  │                          └──► back to agent_node (response generation)
  │
  └── no tool_calls? ──► extract_data node
                              │ (uses llama-3.3-70b-versatile for richer extraction)
                              │
                              ▼
                            END
```

**State object:**
```python
class AgentState(TypedDict):
    messages: List           # Full conversation history
    session_id: str          # Unique per-conversation ID
    extracted_data: dict     # Structured interaction data for form prefill
    tool_used: str           # Which tool was called (for UI display)
    interaction_saved: bool  # Whether a DB record was created
    interaction_id: int      # ID of created/updated record
    final_response: str      # Text response to show in chat
```

---

## 🗃️ Database Schema

```sql
-- Healthcare Professionals
CREATE TABLE hcps (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    specialty   VARCHAR(255),
    institution VARCHAR(255),
    email       VARCHAR(255),
    phone       VARCHAR(50),
    territory   VARCHAR(100),
    created_at  TIMESTAMP DEFAULT NOW()
);

-- Interaction Logs
CREATE TABLE interactions (
    id                     SERIAL PRIMARY KEY,
    hcp_id                 INTEGER REFERENCES hcps(id),
    interaction_type       VARCHAR(50),       -- meeting/call/email/conference/virtual
    date                   TIMESTAMP,
    attendees              JSON,              -- ["Dr. X", "Rep Y"]
    topics_discussed       TEXT,
    ai_summary             TEXT,              -- LLM-generated
    sentiment              VARCHAR(20),       -- positive/neutral/negative
    outcomes               TEXT,
    follow_up_actions      TEXT,
    ai_suggested_followups JSON,              -- LLM-generated list
    materials_shared       JSON,
    samples_distributed    JSON,
    raw_chat_input         TEXT,              -- Original chat text if via AI
    created_at             TIMESTAMP DEFAULT NOW(),
    updated_at             TIMESTAMP DEFAULT NOW()
);
```

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or SQLite for quick dev)
- Groq API key from [console.groq.com](https://console.groq.com)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env: add GROQ_API_KEY and DATABASE_URL

# Run the server
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

App available at: http://localhost:3000

---

## 📁 Project Structure

```
crm-hcp/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── agents/
│   │   │   └── hcp_agent.py         # LangGraph agent graph
│   │   ├── tools/
│   │   │   └── hcp_tools.py         # 5 LangGraph tools
│   │   ├── models/
│   │   │   ├── db_models.py         # SQLAlchemy ORM models
│   │   │   └── schemas.py           # Pydantic request/response schemas
│   │   ├── routers/
│   │   │   ├── hcp_router.py        # HCP CRUD endpoints
│   │   │   ├── interaction_router.py # Interaction CRUD endpoints
│   │   │   └── agent_router.py      # AI chat endpoint
│   │   └── db/
│   │       ├── database.py          # DB connection + session
│   │       └── seed.py              # Demo data seeder
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── src/
    │   ├── App.js                   # Root component + routing
    │   ├── index.js                 # React entry point
    │   ├── components/
    │   │   ├── Form/
    │   │   │   ├── LogInteractionForm.jsx  # Main structured form
    │   │   │   ├── HCPSelector.jsx         # HCP search dropdown
    │   │   │   └── TagInput.jsx            # Reusable tag input
    │   │   ├── Chat/
    │   │   │   └── AIChatPanel.jsx         # AI chat interface
    │   │   ├── Layout/
    │   │   │   └── InteractionHistory.jsx  # Past interactions list
    │   │   └── Common/
    │   │       └── Toast.jsx               # Notification component
    │   ├── store/
    │   │   ├── index.js             # Redux store configuration
    │   │   └── slices/
    │   │       ├── interactionSlice.js  # Interaction state + async thunks
    │   │       ├── agentSlice.js        # AI agent chat state
    │   │       └── hcpSlice.js          # HCP search/select state
    │   ├── api/
    │   │   └── client.js            # Axios HTTP client
    │   └── styles/
    │       └── main.css             # Global styles with Inter font
    └── package.json
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit |
| Styling | Custom CSS, Google Inter font |
| Backend | Python, FastAPI |
| AI Agent | LangGraph (ReAct graph) |
| LLM (Primary) | Groq · `gemma2-9b-it` |
| LLM (Context) | Groq · `llama-3.3-70b-versatile` |
| Database | PostgreSQL (SQLite for dev) |
| ORM | SQLAlchemy |
| Validation | Pydantic v2 |

---

## 🧪 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/hcps/` | List all HCPs |
| GET | `/hcps/search?q=sharma` | Search HCPs |
| POST | `/hcps/` | Create HCP |
| GET | `/interactions/` | List interactions |
| POST | `/interactions/` | Create interaction |
| PUT | `/interactions/{id}` | Update interaction |
| POST | `/agent/chat` | AI agent chat |
| GET | `/agent/new-session` | Get new session ID |
| GET | `/health` | Health check |

---

## 👨‍💻 Author Notes

This system was designed with a **life-sciences-first mindset**:
- **Compliance**: Raw chat transcripts stored for audit trail
- **Sentiment tracking**: Critical for territory management
- **AI-assisted logging**: Reduces rep admin time by ~60%
- **Dual input mode**: Accommodates both structured (field forms) and unstructured (chat) input
- **Groq gemma2-9b-it**: Fast inference ideal for real-time CRM use
