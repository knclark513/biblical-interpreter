#!/usr/bin/env python3
"""
Test OpenAI embeddings with same text as database patterns
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def test_same_text():
    load_dotenv()
    
    # Connect
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== TESTING WITH SAME PATTERN TEXT ===")
    
    # Get a database pattern with its details
    cursor.execute("""
        SELECT pattern_name, short_description, ot_reference, nt_reference, 
               spiritual_meaning, how_reveals_love, embedding 
        FROM narrative_patterns 
        LIMIT 1
    """)
    db_pattern = cursor.fetchone()
    
    print(f"\n1. Database Pattern: {db_pattern['pattern_name']}")
    print(f"   Description: {db_pattern['short_description']}")
    print(f"   OT: {db_pattern['ot_reference']}")
    print(f"   Spiritual: {db_pattern['spiritual_meaning'][:100]}...")
    
    # Create the same embedding text that was likely used
    embedding_texts = [
        # Test different combinations that might have been used
        db_pattern['pattern_name'],
        db_pattern['short_description'] or '',
        f"{db_pattern['pattern_name']} {db_pattern['short_description'] or ''}",
        f"{db_pattern['pattern_name']} {db_pattern['ot_reference'] or ''} {db_pattern['nt_reference'] or ''}",
        f"{db_pattern['pattern_name']} {db_pattern['short_description'] or ''} {db_pattern['spiritual_meaning'] or ''}",
        "Noah flood baptism water salvation",
        "What does the flood teach?"
    ]
    
    print(f"\n2. Testing Different Text Combinations:")
    
    for i, text in enumerate(embedding_texts, 1):
        if not text or not text.strip():
            continue
            
        print(f"\n   Test {i}: '{text[:60]}...'")
        
        try:
            # Get OpenAI embedding
            response = client.embeddings.create(
                input=text,
                model="text-embedding-3-small"
            )
            openai_embedding = response.data[0].embedding
            
            # Convert to database format
            vector_str = '[' + ','.join(f"{x:.10f}" for x in openai_embedding) + ']'
            
            # Test similarity
            cursor.execute("""
                SELECT pattern_name, embedding <=> %s::vector as distance
                FROM narrative_patterns
                ORDER BY embedding <=> %s::vector
                LIMIT 3
            """, (vector_str, vector_str))
            
            results = cursor.fetchall()
            
            if results:
                print(f"      ✓ Found matches!")
                for j, r in enumerate(results):
                    print(f"        {j+1}. {r['pattern_name']}: distance = {r['distance']:.6f}")
            else:
                print(f"      ✗ No matches found")
                
        except Exception as e:
            print(f"      ✗ Error: {e}")
    
    # Test what distances we're actually getting
    print(f"\n3. Distance Analysis:")
    try:
        # Use a simple query text
        response = client.embeddings.create(
            input="Noah flood baptism",
            model="text-embedding-3-small"
        )
        openai_embedding = response.data[0].embedding
        vector_str = '[' + ','.join(f"{x:.10f}" for x in openai_embedding) + ']'
        
        cursor.execute("""
            SELECT pattern_name, embedding <=> %s::vector as distance
            FROM narrative_patterns
            ORDER BY embedding <=> %s::vector
            LIMIT 5
        """, (vector_str, vector_str))
        
        results = cursor.fetchall()
        print(f"   Query: 'Noah flood baptism'")
        
        if results:
            print("   All distances:")
            for r in results:
                print(f"     {r['pattern_name']}: {r['distance']:.6f}")
        else:
            print("   No results returned")
            
    except Exception as e:
        print(f"   Error: {e}")
    
    # NEW TEST: The actual query from the agent
    print(f"\n4. CRITICAL TEST: Actual User Query")
    try:
        response = client.embeddings.create(
            input="What does the flood teach?",
            model="text-embedding-3-small"
        )
        openai_embedding = response.data[0].embedding
        vector_str = '[' + ','.join(f"{x:.10f}" for x in openai_embedding) + ']'
        
        print(f"   Query: 'What does the flood teach?'")
        print(f"   Vector length: {len(openai_embedding)}")
        print(f"   String length: {len(vector_str)}")
        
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
            print(f"   ✓ Found {len(results)} results:")
            for r in results:
                print(f"     {r['pattern_name']}:")
                print(f"       - distance: {r['distance']:.6f}")
                print(f"       - similarity: {r['similarity']:.6f}")
        else:
            print(f"   ✗ NO RESULTS RETURNED - This is the bug!")
            
    except Exception as e:
        print(f"   ✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_same_text()
