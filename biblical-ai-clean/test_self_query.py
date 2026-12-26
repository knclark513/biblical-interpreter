#!/usr/bin/env python3
"""
Test if database embeddings can query themselves
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def test_self_query():
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== SELF-QUERY TEST ===")
    
    # Get embedding from database
    print("\n1. Get pattern 1 embedding from database:")
    cursor.execute("SELECT pattern_id, pattern_name, embedding FROM narrative_patterns WHERE pattern_id = 1")
    pattern = cursor.fetchone()
    
    db_embedding_str = pattern['embedding']
    print(f"   Pattern: {pattern['pattern_name']}")
    print(f"   Embedding type: {type(db_embedding_str)}")
    print(f"   Embedding length: {len(db_embedding_str)}")
    
    # Try to query using its OWN embedding
    print("\n2. Query database with pattern 1's OWN embedding:")
    try:
        cursor.execute("""
            SELECT 
                pattern_name,
                embedding <=> %s::vector as distance
            FROM narrative_patterns
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (db_embedding_str, db_embedding_str))
        
        results = cursor.fetchall()
        
        if results:
            print(f"   ✓ SUCCESS - Found {len(results)} results:")
            for r in results:
                print(f"     {r['pattern_name']}: distance={r['distance']}")
        else:
            print(f"   ✗ FAILED - No results with its OWN embedding!")
            
    except Exception as e:
        print(f"   ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    # Now generate fresh embedding with OpenAI
    print("\n3. Generate NEW embedding for 'flood baptism':")
    response = client.embeddings.create(
        input="flood baptism water salvation",
        model="text-embedding-3-small"
    )
    new_embedding = response.data[0].embedding
    new_embedding_str = '[' + ','.join(map(str, new_embedding)) + ']'
    
    print(f"   New embedding: {len(new_embedding)} dimensions")
    print(f"   String length: {len(new_embedding_str)}")
    
    try:
        cursor.execute("""
            SELECT 
                pattern_name,
                embedding <=> %s::vector as distance
            FROM narrative_patterns
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (new_embedding_str, new_embedding_str))
        
        results = cursor.fetchall()
        
        if results:
            print(f"   ✓ SUCCESS - Found {len(results)} results:")
            for r in results:
                print(f"     {r['pattern_name']}: distance={r['distance']:.4f}")
        else:
            print(f"   ✗ FAILED - No results")
            
    except Exception as e:
        print(f"   ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    # Check actual stored format
    print("\n4. Check stored embedding format:")
    cursor.execute("SELECT embedding::text as emb_text FROM narrative_patterns LIMIT 1")
    result = cursor.fetchone()
    emb_text = result['emb_text']
    
    print(f"   First 200 chars: {emb_text[:200]}")
    print(f"   Last 200 chars: {emb_text[-200:]}")
    
    # Parse to count
    import re
    values = re.findall(r'-?\d+\.\d+', emb_text)
    print(f"   Value count: {len(values)}")

if __name__ == "__main__":
    test_self_query()
