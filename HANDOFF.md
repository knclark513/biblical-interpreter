# Biblical AI Agent — Reference & Handoff Document

**Owner:** Karl Clark  
**Last updated:** May 2026  

---

## What Is This?

The Biblical Interpreter is a cloud-hosted AI application that answers biblical questions through a **Christ-centered hermeneutic** — Karl Clark's theological framework where every passage of Scripture is read through the lens of God's love, with Jesus Christ as the central interpretive key.

It is not a generic Bible chatbot. Every answer is shaped by a seven-article Constitutional Framework (rooted in John 5:19-20) and validated against that constitution before being returned to the user.

---

## Live URLs

| What | URL |
|------|-----|
| **Public interpreter** | https://frontend-two-dun-43.vercel.app |
| **Admin — manage patterns** | https://frontend-two-dun-43.vercel.app/admin.html |
| **API (backend)** | https://biblical-ai-agent-yoqzm2r6ya-uc.a.run.app |
| **API interactive docs** | https://biblical-ai-agent-yoqzm2r6ya-uc.a.run.app/docs |
| **API health check** | https://biblical-ai-agent-yoqzm2r6ya-uc.a.run.app/health |

---

## How It Works (Plain English)

When a user asks a question, the system runs a four-step pipeline:

1. **Retrieve** — The question is converted into a mathematical vector (embedding) using OpenAI. The database finds the 3 most semantically similar biblical *narrative patterns* using cosine similarity search (pgvector).

2. **Generate** — Claude (Anthropic) receives the question, the retrieved patterns, and any prior conversation context, then writes a Christ-centered interpretation. The constitutional framework is injected as a system prompt.

3. **Validate** — A second Claude call scores the interpretation against the constitutional articles, assigning a *Love Score* (1–10). Interpretations scoring 8+ earn a grade of A.

4. **Store** — The question, interpretation, patterns used, love score, and conversation ID are saved to the database for future context in multi-turn conversations.

---

## Architecture

```
User (browser)
    │
    ▼
Vercel (static frontend)
    │  HTTPS POST /ask
    ▼
Google Cloud Run  ←── GCP Secret Manager (API keys)
  FastAPI + Python
  biblical_agent_enhanced.py
    │
    ├──► OpenAI API  (embeddings: text-embedding-3-small)
    ├──► Anthropic API  (generation + validation: claude-sonnet-4)
    │
    ▼
Supabase (PostgreSQL + pgvector)
  ├── narrative_patterns   ← RAG knowledge base with 1536-dim embeddings
  ├── conversations        ← Multi-turn session tracking
  └── interactions         ← Full Q&A history with love scores
```

---

## The Constitutional Framework

Seven articles define how every interpretation must behave:

| Article | Principle |
|---------|-----------|
| I | Love as Foundation — all interpretations reveal God's love |
| II | Christ as Central Lens — John 5:19-20, the Son acts with the Father |
| III | Progressive Revelation — NT takes priority over OT |
| IV | Metaphorical Reading of Violence — apparent divine violence is read metaphorically |
| V | Spiritual Over Literal — Christological meaning is primary |
| VI | Salvific Intent — every passage reveals God's redemptive love |
| VII | Coherence with Love — any interpretation contradicting "God is love" fails |

---

## Narrative Patterns (RAG Knowledge Base)

The system retrieves relevant *patterns* — typological connections between OT and NT — before generating each answer. Each pattern includes:

- OT reference and context
- NT fulfillment
- Christological interpretation
- Spiritual meaning
- How it reveals God's love
- A 1536-dimension embedding for semantic search

**Current patterns in the database:** 12 (plus 3 starter patterns from initial schema setup)

Examples:
- Noah's Flood → Baptism
- Red Sea Crossing → Baptism
- Passover Lamb → Christ
- Circumcision → Master Key for Spiritual Interpretation
- Destruction of Canaanites → Spiritual Conquest of Anti-Love Ideology
- Sabbath → Spiritual Rest in Christ
- Sign of Jonah → Substitutionary Death for Salvation
- Marriage Foundation → Christ & Church Union

---

## Using the Public Interpreter

1. Go to **https://frontend-two-dun-43.vercel.app**
2. Type any biblical question in the text box (or click an example pill)
3. Press **Enter** or click **Interpret →**
4. The response includes:
   - A full Christ-centered interpretation
   - A Love Score badge (e.g. "Love Score 9/10")
   - The patterns that were retrieved to inform the answer

**Note:** The first response after a period of inactivity may take 5–10 seconds (Cloud Run cold start). Subsequent responses are fast.

---

## Admin — Managing Training Patterns

The admin tool at **https://frontend-two-dun-43.vercel.app/admin.html** lets you manage the RAG knowledge base without touching code or the database directly.

### Browse patterns
All patterns are listed in the left sidebar. Click any to see its full details.

### Add a new pattern
1. Click **+ Add Pattern** (top of left sidebar)
2. Fill in the fields:
   - **Pattern Name** *(required)* — e.g. "Tower of Babel → Confusion of Tongues"
   - **Short Description** — one-line summary
   - **OT Reference** — passage + brief description of what happens
   - **NT Reference** — the New Testament counterpart passage
   - **NT Fulfillment** — how the NT fulfills the OT type
   - **Christological Interpretation** — how this points specifically to Christ
   - **Spiritual Meaning** — the deeper spiritual significance
   - **How It Reveals Love** — how this passage reveals God's love
   - **Cross References** — comma-separated (e.g. "Romans 6:3, Col 2:11")
3. Click **Save Pattern**
4. The system automatically generates a semantic embedding — this takes a few seconds

### Edit an existing pattern
1. Click the pattern in the left sidebar
2. Modify any fields in the form
3. Click **Update Pattern** — the embedding is automatically regenerated

### Delete a pattern
1. Open the pattern for editing
2. Click **Delete** (bottom right, in red)
3. Confirm the deletion

**Tip:** The more detailed and theologically rich each field, the better the semantic search will work. Patterns with fully populated fields retrieve more accurately.

---

## Infrastructure Details (for redeployment)

### Google Cloud Run (API)
- **Project:** `biblical-interpreter`
- **Region:** `us-central1`
- **Service name:** `biblical-ai-agent`
- **Source code:** `C:\Users\YOUR_USERNAME\biblical-interpreter\biblical-ai-clean\`
- **Redeploy command:** Run `.\redeploy.ps1` from the project folder

### Vercel (Frontend)
- **Project:** `knclark513-7551s-projects/frontend`
- **Source files:** `C:\Users\YOUR_USERNAME\biblical-interpreter\biblical-ai-clean\frontend\`
- **Redeploy command:** `npx vercel --prod` from the frontend folder
- **Files:**
  - `index.html` — public interpreter
  - `admin.html` — pattern manager
  - `vercel.json` — routing config

### Supabase (Database)
- **Host:** `db.guqwzzgethrxavavljmt.supabase.co`
- **Database:** `postgres`
- **Extensions:** pgvector (enabled)
- **Tables:** `narrative_patterns`, `conversations`, `interactions`
- **Connection string:** stored in GCP Secret Manager as `database-url`

### GCP Secret Manager (API Keys)
Three secrets are stored and injected into Cloud Run at runtime:
- `database-url` — Supabase connection string
- `openai-api-key` — used for embeddings
- `anthropic-api-key` — used for generation and validation

---

## API Endpoints Reference

| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET | `/health` | Returns service status, DB connection, pattern count |
| POST | `/ask` | Ask a biblical question; returns interpretation + love score |
| GET | `/patterns` | List all patterns (name, OT ref, ID) |
| GET | `/patterns/{id}` | Full details of one pattern |
| POST | `/patterns` | Create a new pattern (auto-generates embedding) |
| PUT | `/patterns/{id}` | Update a pattern (regenerates embedding) |
| DELETE | `/patterns/{id}` | Delete a pattern |
| GET | `/conversation/{id}` | Retrieve conversation history |
| GET | `/docs` | Interactive API documentation (Swagger UI) |

### Example API call
```bash
curl -X POST https://biblical-ai-agent-yoqzm2r6ya-uc.a.run.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What does the Red Sea crossing reveal about baptism?", "user_name": "Karl"}'
```

---

## Key Files in the Project

```
biblical-ai-clean/
├── biblical_agent_enhanced.py   Core agent: RAG retrieval, generation, validation
├── api.py                       FastAPI backend with all endpoints
├── schema_complete.sql          Database schema (run once in Supabase SQL Editor)
├── pattern_importer.py          Bulk-import patterns from JSON with embedding generation
├── patterns_full_library.json   The 12 core patterns (source of truth for bulk import)
├── requirements_production.txt  Python dependencies
├── Dockerfile                   Container definition for Cloud Run
├── redeploy.ps1                 One-command Cloud Run redeploy script
└── frontend/
    ├── index.html               Public interpreter UI
    ├── admin.html               Pattern management admin UI
    └── vercel.json              Vercel routing configuration
```

---

## Maintenance Notes

**Adding many patterns at once:** Use `pattern_importer.py` locally rather than the admin UI. Set `DATABASE_URL` and `OPENAI_API_KEY` as environment variables, then run:
```powershell
python pattern_importer.py your_patterns.json
```

**Cold starts:** Cloud Run scales to zero when idle. The first request after idle time takes 5–10 seconds. To eliminate this, change `--min-instances=0` to `--min-instances=1` in `redeploy.ps1` (small ongoing cost).

**Updating the AI model:** The model is set in `biblical_agent_enhanced.py`. Search for `claude-sonnet-4-20250514` to find and update the model string, then redeploy.

**Viewing logs:** In GCP Console → Cloud Run → `biblical-ai-agent` → Logs tab. Filter by severity to see errors vs. info messages.

---

*Built by Karl Clark · May 2026*
