"""
Biblical AI Agent - FastAPI Backend (Test Version)
Simplified for initial deployment without database
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Biblical AI Agent API",
    description="Christ-centered biblical interpretation",
    version="1.0.0-test"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple models
class QueryRequest(BaseModel):
    question: str
    conversation_id: Optional[str] = None

class QueryResponse(BaseModel):
    interpretation: str
    status: str
    timestamp: datetime

# Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Biblical AI Agent API",
        "version": "1.0.0-test",
        "status": "active",
        "message": "Welcome to the Biblical AI Agent!"
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "message": "API is running",
        "database": "not connected (test mode)"
    }

@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Test endpoint - returns simple response
    Full agent integration coming after database setup
    """
    return QueryResponse(
        interpretation=f"Thank you for asking: '{request.question}'. The full Biblical AI Agent will be connected after database migration to Cloud SQL. For now, this confirms your API is deployed and working!",
        status="test_mode",
        timestamp=datetime.now()
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
