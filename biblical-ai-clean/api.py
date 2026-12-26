"""
Biblical AI Agent - FastAPI Backend
Production-ready API for web deployment
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import os
from datetime import datetime

from biblical_agent_enhanced import BiblicalAgent

# Initialize FastAPI app
app = FastAPI(
    title="Biblical AI Agent API",
    description="Christ-centered biblical interpretation using RAG",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent (singleton)
agent = None

@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup — never raises so uvicorn always binds to port"""
    global agent
    try:
        agent = BiblicalAgent()
        print("✓ Biblical AI Agent initialized")
    except Exception as e:
        print(f"✗ Agent initialization error (will retry on first request): {e}")

# Request/Response models
class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500, description="Biblical question")
    conversation_id: Optional[str] = Field(None, description="Continue existing conversation")
    user_name: Optional[str] = Field("anonymous", description="User identifier")

class PatternInfo(BaseModel):
    pattern_name: str
    similarity: float
    distance: float

class QueryResponse(BaseModel):
    interpretation: str
    patterns_used: List[PatternInfo]
    love_score: int
    conversation_id: str
    timestamp: datetime

class HealthResponse(BaseModel):
    status: str
    database: str
    patterns_count: int

# API Endpoints

@app.get("/", response_model=dict)
async def root():
    """Root endpoint - API info"""
    return {
        "name": "Biblical AI Agent API",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "health": "/health",
            "ask": "/ask",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint — always returns 200 so Cloud Run considers the container healthy"""
    if agent is None:
        return HealthResponse(status="starting", database="not_initialized", patterns_count=0)
    if not agent._ensure_db():
        return HealthResponse(status="degraded", database="disconnected", patterns_count=0)
    try:
        agent.cursor.execute("SELECT COUNT(*) FROM narrative_patterns WHERE embedding IS NOT NULL")
        pattern_count = agent.cursor.fetchone()['count']
        return HealthResponse(status="healthy", database="connected", patterns_count=pattern_count)
    except Exception as e:
        return HealthResponse(status="degraded", database=f"error: {str(e)}", patterns_count=0)

@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Main endpoint - Ask a biblical question
    
    Returns Christ-centered interpretation with:
    - Retrieved patterns (RAG)
    - Constitutional validation
    - Love score (1-10)
    - Conversation context
    """
    try:
        # Start or continue conversation
        if not request.conversation_id:
            conversation_id = agent.start_conversation(request.user_name)
        else:
            conversation_id = request.conversation_id
        
        # Get conversation history
        history = agent.get_conversation_history(conversation_id)
        
        # Retrieve relevant patterns (RAG)
        patterns = agent.retrieve_patterns(request.question, top_k=3)
        
        # Generate interpretation
        interpretation = agent.generate_interpretation(
            request.question, 
            patterns, 
            history
        )
        
        # Validate response
        validation = agent.validate_interpretation(interpretation, request.question)
        
        # Save interaction
        agent.save_interaction(
            conversation_id,
            request.question,
            interpretation,
            patterns,
            validation
        )
        
        # Format patterns for response
        pattern_info = [
            PatternInfo(
                pattern_name=p['pattern_name'],
                similarity=p.get('similarity', 0),
                distance=p.get('distance', 0)
            )
            for p in patterns
        ]
        
        return QueryResponse(
            interpretation=interpretation,
            patterns_used=pattern_info,
            love_score=validation['love_score'],
            conversation_id=conversation_id,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/patterns", response_model=List[dict])
async def list_patterns(limit: int = 20):
    """List available patterns in the knowledge base"""
    try:
        agent.cursor.execute("""
            SELECT pattern_id, pattern_name, short_description, ot_reference, nt_reference
            FROM narrative_patterns
            ORDER BY pattern_name
            LIMIT %s
        """, (limit,))
        
        patterns = agent.cursor.fetchall()
        return patterns
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching patterns: {str(e)}")

@app.get("/interactions", response_model=List[dict])
async def list_interactions(limit: int = 50, offset: int = 0):
    """List recent Q&A interactions for review and analytics"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")
        agent.cursor.execute("""
            SELECT
                i.id,
                i.user_query,
                i.interpretation,
                i.patterns_used,
                i.confidence_score,
                i.love_score,
                i.quality_grade,
                i.created_at,
                c.user_name
            FROM interactions i
            LEFT JOIN conversations c ON i.conversation_id = c.conversation_id
            ORDER BY i.created_at DESC
            LIMIT %s OFFSET %s
        """, (limit, offset))
        rows = agent.cursor.fetchall()
        return [dict(r) for r in rows]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/interactions/stats", response_model=dict)
async def interaction_stats():
    """Summary statistics across all interactions"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")
        agent.cursor.execute("""
            SELECT
                COUNT(*)                          AS total_queries,
                ROUND(AVG(love_score)::numeric, 1) AS avg_love_score,
                COUNT(CASE WHEN quality_grade = 'A' THEN 1 END) AS grade_a_count,
                COUNT(CASE WHEN quality_grade = 'B' THEN 1 END) AS grade_b_count,
                MIN(created_at)                   AS first_query,
                MAX(created_at)                   AS last_query
            FROM interactions
        """)
        stats = dict(agent.cursor.fetchone())

        # Most-used patterns
        agent.cursor.execute("""
            SELECT unnest(patterns_used) AS pattern, COUNT(*) AS uses
            FROM interactions
            WHERE patterns_used IS NOT NULL
            GROUP BY pattern
            ORDER BY uses DESC
            LIMIT 5
        """)
        top_patterns = [dict(r) for r in agent.cursor.fetchall()]
        stats["top_patterns"] = top_patterns
        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversation/{conversation_id}", response_model=List[dict])
async def get_conversation(conversation_id: str):
    """Retrieve conversation history"""
    try:
        history = agent.get_conversation_history(conversation_id)
        return history

    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Conversation not found: {str(e)}")


# ── Pattern Management (CRUD) ────────────────────────────────────────────────

class PatternCreate(BaseModel):
    pattern_name: str = Field(..., min_length=2)
    short_description: Optional[str] = None
    ot_reference: Optional[str] = None
    nt_reference: Optional[str] = None
    nt_fulfillment: Optional[str] = None
    christological_interpretation: Optional[str] = None
    spiritual_meaning: Optional[str] = None
    how_reveals_love: Optional[str] = None
    cross_references: Optional[List[str]] = []


def _generate_embedding(pattern: dict) -> str:
    """Build embedding text from pattern fields and call OpenAI."""
    text = " ".join(filter(None, [
        pattern.get("pattern_name", ""),
        pattern.get("short_description", ""),
        pattern.get("ot_reference", ""),
        pattern.get("nt_reference", ""),
        pattern.get("nt_fulfillment", ""),
        pattern.get("christological_interpretation", ""),
        pattern.get("spiritual_meaning", ""),
        pattern.get("how_reveals_love", ""),
    ])).strip()

    response = agent.openai.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    embedding = response.data[0].embedding
    return "[" + ",".join(map(str, embedding)) + "]"


@app.get("/patterns/{pattern_id}", response_model=dict)
async def get_pattern(pattern_id: int):
    """Get full details of a single pattern"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")
        agent.cursor.execute("""
            SELECT pattern_id, pattern_name, short_description,
                   ot_reference, nt_reference, nt_fulfillment,
                   christological_interpretation, spiritual_meaning,
                   how_reveals_love, cross_references, created_at
            FROM narrative_patterns WHERE pattern_id = %s
        """, (pattern_id,))
        row = agent.cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Pattern not found")
        return dict(row)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/patterns", response_model=dict)
async def create_pattern(pattern: PatternCreate):
    """Create a new biblical pattern and generate its embedding"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")

        data = pattern.dict()
        embedding_str = _generate_embedding(data)

        agent.cursor.execute("""
            INSERT INTO narrative_patterns (
                pattern_name, short_description, ot_reference, nt_reference,
                nt_fulfillment, christological_interpretation, spiritual_meaning,
                how_reveals_love, cross_references, embedding
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
            RETURNING pattern_id, pattern_name, created_at
        """, (
            data["pattern_name"], data.get("short_description"),
            data.get("ot_reference"), data.get("nt_reference"),
            data.get("nt_fulfillment"), data.get("christological_interpretation"),
            data.get("spiritual_meaning"), data.get("how_reveals_love"),
            data.get("cross_references", []), embedding_str
        ))
        agent.db.commit()
        row = agent.cursor.fetchone()
        return {"message": "Pattern created", "pattern_id": row["pattern_id"], "pattern_name": row["pattern_name"]}

    except HTTPException:
        raise
    except Exception as e:
        agent.db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/patterns/{pattern_id}", response_model=dict)
async def update_pattern(pattern_id: int, pattern: PatternCreate):
    """Update an existing pattern and regenerate its embedding"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")

        # Confirm it exists
        agent.cursor.execute("SELECT pattern_id FROM narrative_patterns WHERE pattern_id = %s", (pattern_id,))
        if not agent.cursor.fetchone():
            raise HTTPException(status_code=404, detail="Pattern not found")

        data = pattern.dict()
        embedding_str = _generate_embedding(data)

        agent.cursor.execute("""
            UPDATE narrative_patterns SET
                pattern_name = %s, short_description = %s, ot_reference = %s,
                nt_reference = %s, nt_fulfillment = %s,
                christological_interpretation = %s, spiritual_meaning = %s,
                how_reveals_love = %s, cross_references = %s, embedding = %s::vector
            WHERE pattern_id = %s
        """, (
            data["pattern_name"], data.get("short_description"),
            data.get("ot_reference"), data.get("nt_reference"),
            data.get("nt_fulfillment"), data.get("christological_interpretation"),
            data.get("spiritual_meaning"), data.get("how_reveals_love"),
            data.get("cross_references", []), embedding_str, pattern_id
        ))
        agent.db.commit()
        return {"message": "Pattern updated", "pattern_id": pattern_id}

    except HTTPException:
        raise
    except Exception as e:
        agent.db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/patterns/{pattern_id}", response_model=dict)
async def delete_pattern(pattern_id: int):
    """Delete a pattern"""
    try:
        if not agent._ensure_db():
            raise HTTPException(status_code=503, detail="Database unavailable")
        agent.cursor.execute(
            "DELETE FROM narrative_patterns WHERE pattern_id = %s RETURNING pattern_id", (pattern_id,)
        )
        agent.db.commit()
        row = agent.cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Pattern not found")
        return {"message": "Pattern deleted", "pattern_id": pattern_id}
    except HTTPException:
        raise
    except Exception as e:
        agent.db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
