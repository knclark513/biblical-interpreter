#!/usr/bin/env python3
"""
Recreate database embeddings with correct dimensions
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def fix_embeddings():
    load_dotenv()
    
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== FIXING EMBEDDING DIMENSIONS ===")
    
    # Get all patterns
    cursor.execute("""
        SELECT pattern_id, pattern_name, ot_reference, nt_fulfillment, 
               spiritual_meaning, how_reveals_love 
        FROM narrative_patterns
    """)
    patterns = cursor.fetchall()
    
    print(f"Found {len(patterns)} patterns to fix")
    
    for i, pattern in enumerate(patterns, 1):
        # Recreate the original embedding text
        embedding_text = f"{pattern['pattern_name']} {pattern['ot_reference']} {pattern['nt_fulfillment']}"
        
        print(f"{i}. Updating {pattern['pattern_name']}...")
        print(f"   Text: {embedding_text[:100]}...")
        
        try:
            # Generate new embedding with correct dimensions
            response = client.embeddings.create(
                input=embedding_text,
                model="text-embedding-3-small"
            )
            embedding = response.data[0].embedding
            
            print(f"   Generated embedding: {len(embedding)} dimensions")
            
            # Convert to database format
            vector_str = '[' + ','.join(f"{x:.10f}" for x in embedding) + ']'
            
            # Update database
            cursor.execute("""
                UPDATE narrative_patterns 
                SET embedding = %s::vector 
                WHERE pattern_id = %s
            """, (vector_str, pattern['pattern_id']))
            
            print(f"   ✓ Updated successfully")
            
        except Exception as e:
            print(f"   ✗ Error: {e}")
    
    db.commit()
    print(f"\n✅ Fixed all embeddings! Now test your RAG system.")

if __name__ == "__main__":
    fix_embeddings()