#!/usr/bin/env python3
"""
Biblical AI Agent - Aggressive Vector Adapter Approach
"""

import os
import json
import uuid
import argparse
import psycopg2
from psycopg2.extras import RealDictCursor
import anthropic
import openai
from datetime import datetime
from typing import List, Dict, Optional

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

class BiblicalAgent:
    def __init__(self):
        from dotenv import load_dotenv
        load_dotenv()
        
        # Initialize API clients
        self.anthropic = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.openai = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Database connection with explicit isolation
        self.db = psycopg2.connect(
            os.getenv('DATABASE_URL'),
            cursor_factory=RealDictCursor
        )
        self.cursor = self.db.cursor()
        
        # 🔧 REGISTER PGVECTOR TYPES (Aggressive Approach)
        try:
            from psycopg2.extensions import register_adapter, register_type, new_type, AsIs
            from psycopg2 import sql
            
            # Multiple registration approaches
            def adapt_list_to_vector(lst):
                if isinstance(lst, list):
                    return AsIs(f"'[{','.join(map(str, lst))}]'::vector")
                return lst
            
            # Register multiple adapters
            register_adapter(list, adapt_list_to_vector)
            
            print_info("pgvector adapter registered (aggressive)")
            
        except Exception as e:
            print_info(f"Vector adapter registration failed: {e}")
        
        # Clear any cached plans (in autocommit mode)
        old_autocommit = self.db.autocommit
        self.db.autocommit = True
        self.cursor.execute("DISCARD ALL")
        self.db.autocommit = old_autocommit
        
        print_success("Connected to fresh database!")

    def retrieve_patterns(self, query: str, top_k: int = 3) -> List[Dict]:
        """RAG: Retrieve relevant patterns using embeddings - AGGRESSIVE APPROACH"""
        try:
            # Get embedding for query
            print_info(f"Getting embedding for query: {query[:50]}...")
            response = self.openai.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            )
            query_embedding = response.data[0].embedding
            print_info(f"Query embedding: {len(query_embedding)} dimensions")
            
            # 🔍 DEBUG: Show embedding info
            print_info(f"Embedding type: {type(query_embedding)}")
            print_info(f"First 3 values: {query_embedding[:3]}")
            
            # ✅ AGGRESSIVE APPROACH: Multiple fallback methods
            print_info("Executing similarity search (aggressive)...")
            
            # Method 1: Direct parameterized query
            try:
                self.cursor.execute("""
                    SELECT 
                        pattern_id,
                        pattern_name,
                        ot_reference,
                        nt_fulfillment,
                        spiritual_meaning,
                        how_reveals_love,
                        embedding <=> %s as distance,
                        1 - (embedding <=> %s) as similarity
                    FROM narrative_patterns
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> %s
                    LIMIT %s
                """, (query_embedding, query_embedding, query_embedding, top_k))
                
                patterns = self.cursor.fetchall()
                
                if len(patterns) > 0:
                    print_info(f"Method 1 succeeded: Retrieved {len(patterns)} patterns")
                    for p in patterns:
                        print_info(f"  → {p['pattern_name']}: {p['similarity']:.3f} similarity")
                    return patterns
                    
            except Exception as e1:
                print_info(f"Method 1 failed: {e1}")
            
            # Method 2: String interpolation
            try:
                embedding_str = '[' + ','.join(f"{x:.8f}" for x in query_embedding) + ']'
                
                self.cursor.execute(f"""
                    SELECT 
                        pattern_id,
                        pattern_name,
                        ot_reference,
                        nt_fulfillment,
                        spiritual_meaning,
                        how_reveals_love,
                        embedding <=> '{embedding_str}'::vector as distance,
                        1 - (embedding <=> '{embedding_str}'::vector) as similarity
                    FROM narrative_patterns
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> '{embedding_str}'::vector
                    LIMIT {top_k}
                """)
                
                patterns = self.cursor.fetchall()
                
                if len(patterns) > 0:
                    print_info(f"Method 2 succeeded: Retrieved {len(patterns)} patterns")
                    for p in patterns:
                        print_info(f"  → {p['pattern_name']}: {p['similarity']:.3f} similarity")
                    return patterns
                    
            except Exception as e2:
                print_info(f"Method 2 failed: {e2}")
            
            # Method 3: Array constructor
            try:
                embedding_values = ','.join(map(str, query_embedding))
                
                self.cursor.execute(f"""
                    WITH query_vector AS (
                        SELECT ARRAY[{embedding_values}]::float[]::vector as qvec
                    )
                    SELECT 
                        pattern_id,
                        pattern_name,
                        ot_reference,
                        nt_fulfillment,
                        spiritual_meaning,
                        how_reveals_love,
                        embedding <=> qvec as distance,
                        1 - (embedding <=> qvec) as similarity
                    FROM narrative_patterns, query_vector
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> qvec
                    LIMIT {top_k}
                """)
                
                patterns = self.cursor.fetchall()
                
                if len(patterns) > 0:
                    print_info(f"Method 3 succeeded: Retrieved {len(patterns)} patterns")
                    for p in patterns:
                        print_info(f"  → {p['pattern_name']}: {p['similarity']:.3f} similarity")
                    return patterns
                    
            except Exception as e3:
                print_info(f"Method 3 failed: {e3}")
            
            print_error("All methods failed!")
            return []
            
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
                model="claude-sonnet-4-20250514",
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
                model="claude-sonnet-4-20250514",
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
        try:
            # Handle empty patterns gracefully
            pattern_names = [p['pattern_name'] for p in patterns] if patterns else []
            confidence = sum(p['similarity'] for p in patterns) / len(patterns) if patterns else 0.0
            
            self.cursor.execute("""
                INSERT INTO interactions (
                    conversation_id, user_query, interpretation,
                    patterns_used, confidence_score, love_score, quality_grade
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                conversation_id, query, interpretation,
                pattern_names,  # This will be [] if no patterns, which is fine for TEXT[]
                confidence, validation['love_score'], 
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
        print_header("BIBLICAL AI AGENT - AGGRESSIVE APPROACH")
        print_info("✓ Multi-turn conversations")
        print_info("✓ RAG pattern retrieval (aggressive)")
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

    def test_vector_search(self):
        """Test vector search manually"""
        try:
            # Get a known pattern's embedding
            self.cursor.execute("SELECT pattern_name, embedding FROM narrative_patterns LIMIT 1")
            sample = self.cursor.fetchone()
            
            if sample and sample['embedding']:
                print_info(f"Testing with pattern: {sample['pattern_name']}")
                
                # Use that embedding to search
                self.cursor.execute("""
                    SELECT pattern_name, embedding <=> %s as distance
                    FROM narrative_patterns 
                    ORDER BY embedding <=> %s 
                    LIMIT 3
                """, (sample['embedding'], sample['embedding']))
                
                results = self.cursor.fetchall()
                print_info(f"Test search returned {len(results)} results:")
                for r in results:
                    print_info(f"  → {r['pattern_name']}: {r['distance']}")
            else:
                print_error("No patterns with embeddings found!")
                
        except Exception as e:
            print_error(f"Test failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Biblical AI Agent - Aggressive Approach")
    parser.add_argument("query", nargs="?", help="Single query mode")
    parser.add_argument("--session", help="Continue existing conversation")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    parser.add_argument("--test", action="store_true", help="Test vector search")
    
    args = parser.parse_args()
    
    try:
        agent = BiblicalAgent()
        
        if args.test:
            agent.test_vector_search()
        elif args.interactive or not args.query:
            agent.interactive_mode()
        else:
            agent.single_query_mode(args.query, args.session)
            
    except Exception as e:
        print_error(f"Failed to start: {e}")
        import traceback
        traceback.print_exc()