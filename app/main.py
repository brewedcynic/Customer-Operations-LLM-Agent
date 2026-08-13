from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from app.agent.graph import agent_graph
from app.database.db import get_db, init_db
from app.database.seed import seed_data
import os

app = FastAPI(
    title="Customer Operations LLM Agent API",
    description="Autonomous support agent executing multi-step refund workflows, order lookups, and account queries with LangGraph and PostgreSQL.",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    init_db()
    seed_data()

class ChatRequest(BaseModel):
    message: str = Field(..., description="Customer message or query")
    thread_id: Optional[str] = Field("default-session", description="Conversation session ID")
    chat_history: Optional[List[Dict[str, str]]] = Field(default=[], description="Previous chat messages [{role: 'user'/'assistant', content: '...'}]")

class ChatResponse(BaseModel):
    response: str
    customer_sentiment: str
    requires_human: bool
    thread_id: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "Customer Operations LLM Agent API",
        "endpoints": {
            "/chat": "POST - Send a message to the autonomous agent",
            "/docs": "GET - Interactive Swagger documentation"
        }
    }

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    try:
        # Convert incoming chat history to LangChain messages
        langchain_messages = []
        for msg in request.chat_history:
            if msg.get("role") == "user":
                langchain_messages.append(HumanMessage(content=msg.get("content", "")))
            elif msg.get("role") == "assistant":
                langchain_messages.append(AIMessage(content=msg.get("content", "")))
        
        # Add current message
        langchain_messages.append(HumanMessage(content=request.message))

        # Initial state
        initial_state = {
            "messages": langchain_messages,
            "customer_sentiment": "neutral",
            "escalation_required": False,
            "requires_human": False,
            "context_data": {}
        }

        # Run LangGraph workflow
        config = {"configurable": {"thread_id": request.thread_id}}
        final_state = agent_graph.invoke(initial_state, config=config)

        # Extract final assistant message
        messages = final_state.get("messages", [])
        ai_responses = [m.content for m in messages if isinstance(m, AIMessage) and m.content]
        final_response_text = ai_responses[-1] if ai_responses else "I'm sorry, I couldn't process your request."

        return ChatResponse(
            response=final_response_text,
            customer_sentiment=final_state.get("customer_sentiment", "neutral"),
            requires_human=final_state.get("requires_human", False),
            thread_id=request.thread_id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}
