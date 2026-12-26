#!/usr/bin/env python3
"""
Debug the exact agent query
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def debug_agent_query():
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== DEBUG AGENT QUERY ===")
    
    # Generate the exact same embedding as agent
    query = "What does the flood teach? noah baptism water salvation genesis"
    response = client.embeddings.create(input=query, model="text-embedding-3-small")
    embedding = response.data[0].embedding
    vector_string = '[' + ','.join(f"{x:.10f}" for x in embedding) + ']'
    
    print(f"Query: {query}")
    print(f"Vector string length: {len(vector_string)}")
    
    # Test 1: Simple working query
    print(f"\n1. Testing simple query (known to work):")
    try:
        cursor.execute("""
            SELECT pattern_name, embedding <=> %s::vector as distance
            FROM narrative_patterns
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (vector_string, vector_string))
        
        results = cursor.fetchall()
        print(f"   Results: {len(results)}")
        for r in results:
            print(f"     {r['pattern_name']}: {r['distance']:.6f}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test 2: Add WHERE clause
    print(f"\n2. Testing with WHERE embedding IS NOT NULL:")
    try:
        cursor.execute("""
            SELECT pattern_name, embedding <=> %s::vector as distance
            FROM narrative_patterns
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (vector_string, vector_string))
        
        results = cursor.fetchall()
        print(f"   Results: {len(results)}")
        for r in results:
            print(f"     {r['pattern_name']}: {r['distance']:.6f}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test 3: Add similarity calculation
    print(f"\n3. Testing with similarity calculation:")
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
        """, (vector_string, vector_string, vector_string))
        
        results = cursor.fetchall()
        print(f"   Results: {len(results)}")
        for r in results:
            print(f"     {r['pattern_name']}: dist={r['distance']:.6f}, sim={r['similarity']:.6f}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test 4: Add all columns (exact agent query)
    print(f"\n4. Testing EXACT agent query:")
    try:
        cursor.execute("""
            SELECT 
                pattern_id,
                pattern_name,
                ot_reference,
                nt_fulfillment,
                spiritual_meaning,
                how_reveals_love,
                embedding <=> %s::vector as distance,
                1 - (embedding <=> %s::vector) as similarity
            FROM narrative_patterns
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """, (vector_string, vector_string, vector_string))
        
        results = cursor.fetchall()
        print(f"   Results: {len(results)}")
        for r in results:
            print(f"     {r['pattern_name']}: dist={r['distance']:.6f}, sim={r['similarity']:.6f}")
    except Exception as e:
        print(f"   Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 5: Check what's in those columns
    print(f"\n5. Checking column contents:")
    cursor.execute("SELECT * FROM narrative_patterns LIMIT 1")
    pattern = cursor.fetchone()
    for key, value in pattern.items():
        if key != 'embedding':  # Skip the huge embedding
            print(f"     {key}: {value}")

if __name__ == "__main__":
    debug_agent_query()