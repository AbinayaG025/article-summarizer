"""
Q8 - Agent Configuration Microservice
======================================
A FastAPI microservice for managing Agent Configuration resources.
Uses in-memory dictionary as a temporary database.

Endpoints:
  POST   /agents           - Create a new agent
  GET    /agents/{id}      - Get agent by ID
  PUT    /agents/{id}      - Update agent
  DELETE /agents/{id}      - Delete agent
  GET    /agents           - List all agents

Run with:
  pip install fastapi uvicorn
  uvicorn q8_agent_api:app --reload --port 9000
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import uuid
from datetime import datetime

app = FastAPI(
    title="Agent Configuration API",
    description="Microservice for managing AI Agent configurations",
    version="1.0.0"
)

# ─────────────────────────────────────────
# IN-MEMORY DATABASE
# ─────────────────────────────────────────
agents_db: dict = {}


# ─────────────────────────────────────────
# REQUEST / RESPONSE MODELS
# ─────────────────────────────────────────

class CreateAgentRequest(BaseModel):
    name: str = Field(..., min_length=1, description="Agent name (required)")
    type: str = Field(..., min_length=1, description="Agent type e.g. 'classifier', 'summarizer'")
    initial_prompt: str = Field(..., min_length=1, description="The system prompt for this agent")


class UpdateAgentRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    type: Optional[str] = Field(None, min_length=1)
    initial_prompt: Optional[str] = Field(None, min_length=1)


class AgentResponse(BaseModel):
    id: str
    name: str
    type: str
    initial_prompt: str
    created_at: str
    updated_at: str


# ─────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────

@app.post("/agents", response_model=AgentResponse, status_code=201)
def create_agent(request: CreateAgentRequest):
    """
    Create a new agent configuration.
    Returns the created agent with its generated ID.
    """
    agent_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()

    agent = {
        "id": agent_id,
        "name": request.name,
        "type": request.type,
        "initial_prompt": request.initial_prompt,
        "created_at": now,
        "updated_at": now
    }

    agents_db[agent_id] = agent
    return agent


@app.get("/agents", response_model=list[AgentResponse])
def list_agents():
    """
    List all agent configurations.
    """
    return list(agents_db.values())


@app.get("/agents/{agent_id}", response_model=AgentResponse)
def get_agent(agent_id: str):
    """
    Retrieve a specific agent configuration by ID.
    Returns 404 if not found.
    """
    agent = agents_db.get(agent_id)
    if not agent:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found."
        )
    return agent


@app.put("/agents/{agent_id}", response_model=AgentResponse)
def update_agent(agent_id: str, request: UpdateAgentRequest):
    """
    Update an existing agent configuration.
    Only provided fields are updated (partial update).
    Returns 404 if agent not found.
    """
    agent = agents_db.get(agent_id)
    if not agent:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found."
        )

    # Only update fields that were actually provided
    if request.name is not None:
        agent["name"] = request.name
    if request.type is not None:
        agent["type"] = request.type
    if request.initial_prompt is not None:
        agent["initial_prompt"] = request.initial_prompt

    agent["updated_at"] = datetime.utcnow().isoformat()
    agents_db[agent_id] = agent
    return agent


@app.delete("/agents/{agent_id}", status_code=200)
def delete_agent(agent_id: str):
    """
    Delete an agent configuration by ID.
    Returns 404 if not found.
    """
    if agent_id not in agents_db:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found."
        )
    deleted = agents_db.pop(agent_id)
    return {
        "message": f"Agent '{deleted['name']}' deleted successfully.",
        "id": agent_id
    }


@app.get("/")
def health():
    return {
        "status": "running",
        "total_agents": len(agents_db),
        "service": "Agent Configuration API v1.0"
    }