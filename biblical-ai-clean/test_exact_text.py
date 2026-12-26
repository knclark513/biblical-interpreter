#!/usr/bin/env python3
"""
Test with exact text from database
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def test_exact_text():
    load_dotenv()
    
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== TESTING WITH EXACT DATABASE TEXT ===")
    
    # The exact text used for pattern 1
    exact_text = "Noah's Flood → Baptism Genesis 6-9: The flood waters saved Noah's family in the ark 1 Peter 3:20-21: Baptism now saves us through Christ's resurrection"
    
    print(f"\n1. Testing with EXACT database text:")
    print(f"   '{exact_text}'")
    
    response = client.embeddings.create(
        input=exact_text,
        model="text-embedding-3-small"
    )
    embedding = response.data[0].embedding
    vector_str = '[' + ','.join(map(str, embedding)) + ']'
    
    try:
        cursor.execute("""
            SELECT 
                pattern_name, 
                embedding <=> %s::vector as distance,
                1 - (embedding <=> %s::vector) as similarity
            FROM narrative_patterns
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (vector_str, vector_str, vector_str))
        
        results = cursor.fetchall()
        
        if results:
            print(f"\n   ✓ SUCCESS - Found {len(results)} results:")
            for r in results:
                print(f"     {r['pattern_name']}:")
                print(f"       distance: {r['distance']:.6f}")
                print(f"       similarity: {r['similarity']:.6f}")
        else:
            print(f"\n   ✗ FAILED - No results")
            
    except Exception as e:
        print(f"\n   ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    # Now test with user query
    print(f"\n2. Testing with user query:")
    user_query = "What does the flood teach?"
    print(f"   '{user_query}'")
    
    response = client.embeddings.create(
        input=user_query,
        model="text-embedding-3-small"
    )
    embedding = response.data[0].embedding
    vector_str = '[' + ','.join(map(str, embedding)) + ']'
    
    try:
        cursor.execute("""
            SELECT 
                pattern_name, 
                embedding <=> %s::vector as distance,
                1 - (embedding <=> %s::vector) as similarity
            FROM narrative_patterns
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (vector_str, vector_str, vector_str))
        
        results = cursor.fetchall()
        
        if results:
            print(f"\n   ✓ SUCCESS - Found {len(results)} results:")
            for r in results:
                print(f"     {r['pattern_name']}:")
                print(f"       distance: {r['distance']:.6f}")
                print(f"       similarity: {r['similarity']:.6f}")
        else:
            print(f"\n   ✗ FAILED - No results")
            
    except Exception as e:
        print(f"\n   ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    # Check what model was used for database embeddings
    print(f"\n3. Checking database embedding format:")
    cursor.execute("SELECT pattern_name, embedding FROM narrative_patterns LIMIT 1")
    pattern = cursor.fetchone()
    
    db_embedding_str = pattern['embedding']
    print(f"   Database embedding type: {type(db_embedding_str)}")
    print(f"   Database embedding length: {len(db_embedding_str)}")
    print(f"   First 100 chars: {db_embedding_str[:100]}")
    
    # Count dimensions
    import re
    values = re.findall(r'-?\d+\.?\d*', db_embedding_str)
    print(f"   Dimension count: {len(values)}")
    print(f"   First 3 values: {values[:3]}")

if __name__ == "__main__":
    test_exact_text()
