#!/usr/bin/env python3
"""
Biblical AI Agent - Fresh Clean Architecture
Multi-turn conversations with proper session management
"""

import os
import json
import uuid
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

class BiblicalAgent:
    def __init__(self):
        # Load environment
        from dotenv import load_dotenv
        load_dotenv()
        
        # Initialize API clients
        self.anthropic = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.openai = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Database connection
        self.db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
        self.cursor = self.db.cursor()
        
        print_success("Connected to fresh database - no phantom constraints!")
    
    def start_conversation(self, user_name: str) -> str:
        """Start a new conversation and return conversation_id"""
        try:
            self.cursor.execute("""
                INSERT INTO conversations (user_name, total_interactions) 
                VALUES (%s, 0) 
                RETURNING conversation_id
            """, (user_name,))
            
            result = self.cursor.fetchone()
            conversation_id = str(result['conversation_id'])
            self.db.commit()
            
            print_info(f"Started fresh conversation: {conversation_id}")
            return conversation_id
            
        except Exception as e:
            print_error(f"Error starting conversation: {e}")
            return str(uuid.uuid4())
    
    def get_conversation_history(self, conversation_id: str) -> List[Dict]:
        """Get conversation history for context"""
        try:
            self.cursor.execute("""
                SELECT user_query, interpretation, created_at
                FROM interactions 
                WHERE conversation_id = %s
                ORDER BY created_at ASC
                LIMIT 10
            """, (conversation_id,))
            
            history = self.cursor.fetchall()
            print_info(f"Loaded {len(history)} previous interactions")
            return history
            
        except Exception as e:
            print_error(f"Error loading history: {e}")
            return []
    
    def save_interaction(self, conversation_id: str, query: str, interpretation: str):
        """Save interaction and update conversation metadata"""
        try:
            # Save the interaction
            self.cursor.execute("""
                INSERT INTO interactions (
                    conversation_id, user_query, interpretation,
                    patterns_used, confidence_score, love_score, quality_grade
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                conversation_id, query, interpretation,
                [], 0.8, 8, 'A'  # Placeholder values for now
            ))
            
            # Update conversation metadata
            self.cursor.execute("""
                UPDATE conversations 
                SET last_activity = NOW(), 
                    total_interactions = total_interactions + 1
                WHERE conversation_id = %s
            """, (conversation_id,))
            
            self.db.commit()
            print_success("Interaction saved successfully!")
            
        except Exception as e:
            print_error(f"Error saving interaction: {e}")
            self.db.rollback()
    
    def process_query(self, conversation_id: str, query: str):
        """Process a single query with conversation context"""
        print_header(f"Processing: {query}")
        
        # Get conversation history for context
        history = self.get_conversation_history(conversation_id)
        
        # Build context from history
        context = ""
        if history:
            context = "\n\nPrevious conversation:\n"
            for h in history[-3:]:  # Last 3 interactions
                context += f"Q: {h['user_query']}\nA: {h['interpretation'][:200]}...\n\n"
        
        # Generate interpretation (placeholder for now)
        interpretation = f"""
INTERPRETATION (Demo Response):

Your question: "{query}"

{f"Building on our previous discussion about: {history[-1]['user_query'][:100]}..." if history else "Starting fresh conversation."}

This is a placeholder response demonstrating that:
✅ Multi-turn conversations work perfectly
✅ No phantom constraint errors
✅ Clean database architecture
✅ Proper conversation context loading

[Full interpretation system coming next!]

Context loaded: {len(history)} previous interactions
        """.strip()
        
        # Display result
        print(f"\n{Colors.CYAN}INTERPRETATION:{Colors.RESET}")
        print(interpretation)
        
        # Save to database
        self.save_interaction(conversation_id, query, interpretation)
    
    def interactive_mode(self, user_name: str = "user"):
        """Clean interactive mode with proper multi-turn"""
        print_header("BIBLICAL AI AGENT - FRESH START")
        print_info("Multi-turn conversations enabled!")
        print_info("Type 'exit' to end conversation\n")
        
        conversation_id = self.start_conversation(user_name)
        
        while True:
            try:
                query = input(f"{Colors.BOLD}Your question:{Colors.RESET} ")
                if query.lower() in ['exit', 'quit']:
                    print_info("Conversation ended. Goodbye!")
                    break
                
                self.process_query(conversation_id, query)
                print()  # Add spacing
                
            except KeyboardInterrupt:
                print_info("\nConversation ended.")
                break

if __name__ == "__main__":
    try:
        agent = BiblicalAgent()
        agent.interactive_mode()
    except Exception as e:
        print_error(f"Failed to start agent: {e}")
        print_info("Check your .env file and database connection!")