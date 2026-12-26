-- Biblical AI Agent - Complete Fresh Database Schema
-- No phantom constraints guaranteed!

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- 1. Conversations table (tracks multi-turn sessions)
CREATE TABLE conversations (
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_name VARCHAR(100),
    total_interactions INTEGER DEFAULT 0,
    last_activity TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_conversations_user ON conversations(user_name);
CREATE INDEX idx_conversations_activity ON conversations(last_activity);

-- 2. Interactions table (stores Q&A, NO UNIQUE CONSTRAINT on conversation_id!)
CREATE TABLE interactions (
    id SERIAL PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(conversation_id),
    user_query TEXT NOT NULL,
    interpretation TEXT NOT NULL,
    patterns_used TEXT[],
    confidence_score FLOAT,
    love_score INTEGER,
    quality_grade VARCHAR(2),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_interactions_conversation ON interactions(conversation_id);
CREATE INDEX idx_interactions_created ON interactions(created_at);

-- 3. Narrative patterns table (for RAG)
CREATE TABLE narrative_patterns (
    pattern_id SERIAL PRIMARY KEY,
    pattern_name TEXT NOT NULL,
    short_description TEXT,
    ot_reference TEXT,
    nt_reference TEXT,
    nt_fulfillment TEXT,
    christological_interpretation TEXT,
    spiritual_meaning TEXT,
    how_reveals_love TEXT,
    cross_references TEXT[],
    embedding vector(1536),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_pattern_name ON narrative_patterns(pattern_name);
CREATE INDEX idx_pattern_embedding ON narrative_patterns 
    USING ivfflat (embedding vector_cosine_ops) 
    WITH (lists = 100);

-- 4. Sample patterns (starter data)
INSERT INTO narrative_patterns (
    pattern_name, ot_reference, nt_fulfillment, 
    spiritual_meaning, how_reveals_love
) VALUES 
(
    'Noah''s Flood → Baptism',
    'Genesis 6-9: The flood waters saved Noah''s family in the ark',
    '1 Peter 3:20-21: Baptism now saves us through Christ''s resurrection',
    'The flood waters prefigure baptism - death to old self, resurrection to new life in Christ',
    'God provides salvation through judgment, rescuing us through Christ just as He rescued Noah'
),
(
    'Red Sea Crossing → Baptism',
    'Exodus 14: Israel crosses through water, escaping slavery',
    '1 Corinthians 10:1-2: Baptized into Moses in the cloud and sea',
    'Passing through water represents deliverance from bondage into freedom',
    'God''s love delivers us from slavery to sin through baptism into Christ'
),
(
    'Passover Lamb → Christ',
    'Exodus 12: Lamb''s blood saves from death',
    '1 Corinthians 5:7: Christ our Passover lamb has been sacrificed',
    'The unblemished lamb whose blood brings salvation points to Christ',
    'God provides a substitute sacrifice out of love, sparing us through Christ''s blood'
);

-- Verify tables created
SELECT 'Schema created successfully!' as status;
SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;
