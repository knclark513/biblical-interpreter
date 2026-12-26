#!/usr/bin/env python3
"""
Test which string formatting works
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def test_formatting():
    load_dotenv()
    
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== TESTING STRING FORMATTING ===")
    
    response = client.embeddings.create(
        input="What does the flood teach?",
        model="text-embedding-3-small"
    )
    openai_embedding = response.data[0].embedding
    
    # Test different formatting methods
    methods = {
        "str()": '[' + ','.join(map(str, openai_embedding)) + ']',
        "f:.10f": '[' + ','.join(f"{x:.10f}" for x in openai_embedding) + ']',
        "f:.8f": '[' + ','.join(f"{x:.8f}" for x in openai_embedding) + ']',
        "repr()": '[' + ','.join(map(repr, openai_embedding)) + ']',
    }
    
    for name, vector_str in methods.items():
        print(f"\nMethod: {name}")
        print(f"  Length: {len(vector_str)}")
        print(f"  First 100 chars: {vector_str[:100]}")
        
        try:
            cursor.execute("""
                SELECT 
                    pattern_name, 
                    embedding <=> %s::vector as distance
                FROM narrative_patterns
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> %s::vector
                LIMIT 3
            """, (vector_str, vector_str))
            
            results = cursor.fetchall()
            
            if results:
                print(f"  ✓ SUCCESS - Found {len(results)} results:")
                for r in results:
                    print(f"    - {r['pattern_name']}: {r['distance']:.6f}")
            else:
                print(f"  ✗ FAILED - No results")
                
        except Exception as e:
            print(f"  ✗ ERROR: {e}")

if __name__ == "__main__":
    test_formatting()
