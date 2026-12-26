#!/usr/bin/env python3
"""
Biblical AI Agent - Enhanced with RAG + Constitutional Validation
Clean architecture, no phantom constraints!
"""

import os
import json
import uuid
import argparse
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
from typing import List, Dict, Optional

# ── httpx compatibility patch ────────────────────────────────────────────────
# httpx 0.28+ removed the `proxies` parameter from Client.__init__.
# Older anthropic/openai SDK builds pass proxies=None, causing a TypeError.
# Patch both Client and AsyncClient to silently drop the argument so the app
# works with any combination of SDK and httpx versions.
import httpx as _httpx
_orig_client = _httpx.Client.__init__
_orig_async  = _httpx.AsyncClient.__init__
def _patched_client(self, *a, **kw): kw.pop('proxies', None); _orig_client(self, *a, **kw)
def _patched_async(self,  *a, **kw): kw.pop('proxies', None); _orig_async(self,  *a, **kw)
_httpx.Client.__init__      = _patched_client
_httpx.AsyncClient.__init__ = _patched_async
# ────────────────────────────────────────────────────────────────────────────

import anthropic
import openai

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_info(msg): print(f"{Colors.BLUE}ℹ{Colors.RESET} {msg}")
def print_success(msg): print(f"{Colors.GREEN}✓{Colors.RESET} {msg}")
def print_error(msg): print(f"{Colors.RED}✗{Colors.RESET} {msg}")
def print_header(msg): print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}\n{msg}\n{'='*70}{Colors.RESET}")

# Constitutional Framework
CONSTITUTIONAL_ARTICLES = """
Article I: Love as Foundation
All interpretations must produce understanding of God's love as the ultimate reality.

Article II: Christ as Central Lens  
Jesus Christ is the Logos through whom all Scripture must be interpreted.
Per John 5:19-20, the Son does nothing apart from the Father.

Article III: Progressive Revelation
Later revelation (NT) takes interpretive priority over earlier revelation (OT).

Article IV: Metaphorical Reading of Violence
Apparent divine violence in the OT must be read metaphorically.

Article V: Spiritual Over Literal
Physical/historical readings are secondary to spiritual/Christological meanings.

Article VI: Salvific Intent
Every passage reveals God's redemptive love.

Article VII: Coherence with Love
Any interpretation contradicting "God is love" fails the test.
"""

def _build_db_connection():
    """
    Build a psycopg2 connection using DATABASE_URL.
    Works for both local dev and Cloud Run (Supabase).
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set")
    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)


class BiblicalAgent:
    def __init__(self):
        from dotenv import load_dotenv
        load_dotenv()

        # Initialize API clients — strip whitespace to handle PowerShell pipe artifacts
        anthropic_key = (os.getenv('ANTHROPIC_API_KEY') or '').strip()
        openai_key    = (os.getenv('OPENAI_API_KEY')    or '').strip()

        print_info(f"ANTHROPIC_API_KEY present: {bool(anthropic_key)}, length: {len(anthropic_key)}")
        print_info(f"OPENAI_API_KEY present:    {bool(openai_key)}, length: {len(openai_key)}")
        print_info(f"CLOUD_SQL_CONNECTION_NAME: {os.getenv('CLOUD_SQL_CONNECTION_NAME', 'NOT SET')}")

        self.anthropic = anthropic.Anthropic(api_key=anthropic_key or None)
        self.openai    = openai.OpenAI(api_key=openai_key or None)

        # Database connection — non-fatal at startup so container always starts
        self.db = None
        self.cursor = None
        self._connect_db()

    def _connect_db(self) -> bool:
        """Attempt to open (or reopen) the database connection. Returns True on success."""
        try:
            if self.db:
                try:
                    self.db.close()
                except Exception:
                    pass
            self.db = _build_db_connection()
            try:
                from pgvector.psycopg2 import register_vector
                register_vector(self.db)
                print_info("pgvector registered")
            except Exception as e:
                print_info(f"pgvector registration skipped: {e} (not critical)")
            self.cursor = self.db.cursor()
            self.db.commit()
            self.db.autocommit = True
            self.cursor.execute("DISCARD ALL")
            self.db.autocommit = False
            print_success("Connected to database!")
            return True
        except Exception as e:
            print_error(f"Database connection failed: {e}")
            self.db = None
            self.cursor = None
            return False

    def _ensure_db(self) -> bool:
        """Guarantee a live connection before any DB operation. Reconnects if needed."""
        if self.db is not None and self.cursor is not None:
            try:
                self.cursor.execute("SELECT 1")
                return True
            except Exception:
                pass  # Connection dropped — fall through to reconnect
        return self._connect_db()
    
    def retrieve_patterns(self, query: str, top_k: int = 3) -> List[Dict]:
        """RAG: Retrieve relevant patterns using embeddings"""
        if not self._ensure_db():
            print_error("Database unavailable — returning empty patterns")
            return []
        try:
            # Get embedding for query
            print_info(f"Getting embedding for query: {query[:50]}...")
            response = self.openai.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            )
            query_embedding = response.data[0].embedding
            print_info(f"Query embedding: {len(query_embedding)} dimensions")
            
            # 🔧 ALTERNATIVE APPROACH: Insert into temp table first
            print_info("Creating temporary query vector...")
            
            # Drop temp table if exists
            self.cursor.execute("DROP TABLE IF EXISTS temp_query_vector")
            
            # Create temp table
            self.cursor.execute("""
                CREATE TEMP TABLE temp_query_vector (
                    id INTEGER PRIMARY KEY DEFAULT 1,
                    qvec VECTOR(1536)
                )
            """)
            
            # Convert to string
            embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'
            
            # Insert query vector
            self.cursor.execute("""
                INSERT INTO temp_query_vector (qvec) VALUES (%s::vector)
            """, (embedding_str,))
            
            print_info("Executing similarity search...")
            
            # Query using temp table
            self.cursor.execute(f"""
                SELECT 
                    np.pattern_id,
                    np.pattern_name,
                    np.ot_reference,
                    np.nt_fulfillment,
                    np.spiritual_meaning,
                    np.how_reveals_love,
                    np.embedding <=> tq.qvec as distance,
                    1 - (np.embedding <=> tq.qvec) as similarity
                FROM narrative_patterns np, temp_query_vector tq
                WHERE np.embedding IS NOT NULL
                ORDER BY np.embedding <=> tq.qvec
                LIMIT {top_k}
            """)
            
            patterns = self.cursor.fetchall()
            print_info(f"Retrieved {len(patterns)} relevant patterns")
            
            # Show what we got
            for pattern in patterns:
                print_info(f"  → {pattern['pattern_name']}: distance={pattern['distance']:.4f}, similarity={pattern['similarity']:.1%}")
            
            # Cleanup
            self.cursor.execute("DROP TABLE IF EXISTS temp_query_vector")
            
            return patterns
            
        except Exception as e:
            print_error(f"Pattern retrieval error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def validate_interpretation(self, interpretation: str, query: str) -> Dict:
        """Constitutional validation"""
        try:
            validation_prompt = f"""
You are a theological validator for Christ-centered biblical interpretation.

CONSTITUTIONAL FRAMEWORK:
{CONSTITUTIONAL_ARTICLES}

USER QUERY: {query}

INTERPRETATION: {interpretation}

Validate this interpretation. Respond with ONLY valid JSON (no markdown):

{{
  "passes_john_5_test": true/false,
  "love_score": 1-10,
  "love_reasoning": "brief explanation",
  "overall_valid": true/false
}}
"""
            
            response = self.anthropic.messages.create(
                model="claude-sonnet-5",
                max_tokens=1000,
                messages=[{"role": "user", "content": validation_prompt}]
            )
            
            # Parse JSON response
            response_text = response.content[0].text.strip()
            response_text = response_text.replace('```json', '').replace('```', '').strip()
            validation = json.loads(response_text)
            
            print_info(f"Validation: Love Score {validation['love_score']}/10")
            return validation
            
        except Exception as e:
            print_error(f"Validation error: {e}")
            return {
                "passes_john_5_test": True,
                "love_score": 5,
                "love_reasoning": "Unable to validate",
                "overall_valid": True
            }
    
    def generate_interpretation(self, query: str, patterns: List[Dict], history: List[Dict]) -> str:
        """Generate Christ-centered interpretation"""
        try:
            # Build context
            context = ""
            if history:
                context = "\n\nPREVIOUS CONVERSATION:\n"
                for h in history[-3:]:
                    context += f"Q: {h['user_query']}\nA: {h['interpretation'][:150]}...\n\n"
            
            # Build patterns context
            patterns_text = ""
            if patterns:
                patterns_text = "\n\nRELEVANT PATTERNS:\n"
                for p in patterns:
                    patterns_text += f"""
Pattern: {p['pattern_name']}
OT: {p['ot_reference']}
NT: {p['nt_fulfillment']}
Meaning: {p['spiritual_meaning']}
Love: {p['how_reveals_love']}
Relevance: {p['similarity']:.0%}

"""
            
            synthesis_prompt = f"""
You are a biblical interpretation assistant using Karl Clark's Christ-centered hermeneutic.

CONSTITUTIONAL FRAMEWORK:
{CONSTITUTIONAL_ARTICLES}
{patterns_text}{context}

USER QUESTION: {query}

Provide a comprehensive, Christ-centered interpretation that:
1. Synthesizes insights from the retrieved patterns
2. References scripture naturally
3. Builds on previous conversation context (if any)
4. Reveals God's love
5. Maintains a warm, pastoral tone

Include 2-3 scripture citations.
"""
            
            response = self.anthropic.messages.create(
                model="claude-sonnet-5",
                max_tokens=3000,
                messages=[{"role": "user", "content": synthesis_prompt}]
            )
            
            interpretation = response.content[0].text
            print_success("Interpretation generated")
            return interpretation
            
        except Exception as e:
            print_error(f"Generation error: {e}")
            return f"Error generating interpretation: {str(e)}"
    
    def start_conversation(self, user_name: str) -> str:
        """Start new conversation"""
        if not self._ensure_db():
            return str(uuid.uuid4())
        try:
            self.cursor.execute("""
                INSERT INTO conversations (user_name, total_interactions) 
                VALUES (%s, 0) 
                RETURNING conversation_id
            """, (user_name,))
            
            result = self.cursor.fetchone()
            conversation_id = str(result['conversation_id'])
            self.db.commit()
            
            print_info(f"Started conversation: {conversation_id[:8]}...")
            return conversation_id
            
        except Exception as e:
            print_error(f"Error starting conversation: {e}")
            return str(uuid.uuid4())
    
    def get_conversation_history(self, conversation_id: str) -> List[Dict]:
        """Get conversation history"""
        if not self._ensure_db():
            return []
        try:
            self.cursor.execute("""
                SELECT user_query, interpretation, created_at
                FROM interactions 
                WHERE conversation_id = %s
                ORDER BY created_at ASC
            """, (conversation_id,))
            
            history = self.cursor.fetchall()
            if history:
                print_info(f"Loaded {len(history)} previous interactions")
            return history
            
        except Exception as e:
            print_error(f"Error loading history: {e}")
            return []
    
    def save_interaction(self, conversation_id: str, query: str,
                        interpretation: str, patterns: List[Dict],
                        validation: Dict):
        """Save interaction"""
        if not self._ensure_db():
            print_error("Database unavailable — interaction not saved")
            return
        try:
            pattern_names = [p['pattern_name'] for p in patterns] if patterns else []
            confidence = sum(p['similarity'] for p in patterns) / len(patterns) if patterns else 0.0
            
            self.cursor.execute("""
                INSERT INTO interactions (
                    conversation_id, user_query, interpretation,
                    patterns_used, confidence_score, love_score, quality_grade
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                conversation_id, query, interpretation,
                pattern_names, confidence, validation['love_score'], 
                'A' if validation['love_score'] >= 8 else 'B'
            ))
            
            self.cursor.execute("""
                UPDATE conversations 
                SET last_activity = NOW(), 
                    total_interactions = total_interactions + 1
                WHERE conversation_id = %s
            """, (conversation_id,))
            
            self.db.commit()
            print_success("Interaction saved!")
            
        except Exception as e:
            print_error(f"Error saving: {e}")
            self.db.rollback()
    
    def process_query(self, conversation_id: str, query: str):
        """Process query with full pipeline"""
        print_header(f"Query: {query}")
        
        # 1. Get history
        history = self.get_conversation_history(conversation_id)
        
        # 2. Retrieve patterns (RAG)
        patterns = self.retrieve_patterns(query)
        
        # 3. Generate interpretation
        interpretation = self.generate_interpretation(query, patterns, history)
        
        # 4. Validate
        validation = self.validate_interpretation(interpretation, query)
        
        # 5. Display
        print(f"\n{Colors.CYAN}INTERPRETATION:{Colors.RESET}")
        print(interpretation)
        print(f"\n{Colors.YELLOW}Quality: Love Score {validation['love_score']}/10{Colors.RESET}")
        
        # 6. Save
        self.save_interaction(conversation_id, query, interpretation, patterns, validation)
    
    def interactive_mode(self, user_name: str = "user"):
        """Interactive conversation mode"""
        print_header("BIBLICAL AI AGENT - FULL FEATURES")
        print_info("✓ Multi-turn conversations")
        print_info("✓ RAG pattern retrieval")
        print_info("✓ Constitutional validation")
        print_info("✓ No phantom constraints!")
        print_info("\nType 'exit' to end\n")
        
        conversation_id = self.start_conversation(user_name)
        
        while True:
            try:
                query = input(f"{Colors.BOLD}Your question:{Colors.RESET} ")
                if query.lower() in ['exit', 'quit', 'q']:
                    print_info("Goodbye!")
                    break
                
                if query.strip():
                    self.process_query(conversation_id, query)
                    print()
                
            except KeyboardInterrupt:
                print_info("\nGoodbye!")
                break
    
    def single_query_mode(self, query: str, conversation_id: Optional[str] = None):
        """Single query mode (for command line)"""
        if not conversation_id:
            conversation_id = self.start_conversation("cli-user")
        
        self.process_query(conversation_id, query)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Biblical AI Agent")
    parser.add_argument("query", nargs="?", help="Single query mode")
    parser.add_argument("--session", help="Continue existing conversation")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    
    args = parser.parse_args()
    
    try:
        agent = BiblicalAgent()
        
        if args.interactive or not args.query:
            agent.interactive_mode()
        else:
            agent.single_query_mode(args.query, args.session)
            
    except Exception as e:
        print_error(f"Failed to start: {e}")
        import traceback
        traceback.print_exc()
