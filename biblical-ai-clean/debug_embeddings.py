#!/usr/bin/env python3
"""
Embedding Compatibility Debug Script
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def debug_embeddings():
    load_dotenv()
    
    # Connect
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    
    print("=== EMBEDDING COMPATIBILITY TEST ===")
    
    # Test 1: Get database embedding
    print("\n1. Database Embedding:")
    cursor.execute("SELECT pattern_name, embedding FROM narrative_patterns LIMIT 1")
    db_pattern = cursor.fetchone()
    
    db_embedding = db_pattern['embedding']
    print(f"   Pattern: {db_pattern['pattern_name']}")
    print(f"   Type: {type(db_embedding)}")
    print(f"   Length: {len(db_embedding) if hasattr(db_embedding, '__len__') else 'No length'}")
    print(f"   First 3: {db_embedding[:3] if hasattr(db_embedding, '__getitem__') else 'No indexing'}")
    
    # Test 2: Get OpenAI embedding
    print("\n2. OpenAI Embedding:")
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    response = client.embeddings.create(
        input="What does the flood teach?",
        model="text-embedding-3-small"
    )
    openai_embedding = response.data[0].embedding
    
    print(f"   Type: {type(openai_embedding)}")
    print(f"   Length: {len(openai_embedding)}")
    print(f"   First 3: {openai_embedding[:3]}")
    
    # Test 3: Try to insert OpenAI embedding into temp table
    print("\n3. Testing OpenAI Embedding Insert:")
    try:
        cursor.execute("""
            CREATE TEMP TABLE test_embeddings (
                id SERIAL PRIMARY KEY,
                source TEXT,
                embedding VECTOR(1536)
            )
        """)
        
        # Try to insert OpenAI embedding
        cursor.execute("""
            INSERT INTO test_embeddings (source, embedding)
            VALUES (%s, %s)
        """, ("openai", openai_embedding))
        
        print("   ✓ Successfully inserted OpenAI embedding")
        
        # Test 4: Query with the inserted embedding
        print("\n4. Testing Query with Inserted OpenAI Embedding:")
        cursor.execute("""
            SELECT source, embedding <=> %s as distance
            FROM test_embeddings
            WHERE source = 'openai'
        """, (openai_embedding,))
        
        result = cursor.fetchone()
        print(f"   ✓ Query succeeded: distance = {result['distance']}")
        
        # Test 5: Cross-query between database and OpenAI embeddings
        print("\n5. Testing Cross-Compatibility:")
        cursor.execute("""
            SELECT 
                np.pattern_name,
                np.embedding <=> te.embedding as distance
            FROM narrative_patterns np, test_embeddings te
            WHERE te.source = 'openai'
            ORDER BY np.embedding <=> te.embedding
            LIMIT 3
        """)
        
        results = cursor.fetchall()
        print(f"   ✓ Cross-query succeeded: {len(results)} results")
        for r in results:
            print(f"     → {r['pattern_name']}: {r['distance']}")
            
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 6: Try direct parameterized query (like the failing one)
    print("\n6. Testing Direct Parameterized Query (The Failing Case):")
    try:
        cursor.execute("""
            SELECT 
                pattern_name,
                embedding <=> %s as distance
            FROM narrative_patterns
            ORDER BY embedding <=> %s
            LIMIT 3
        """, (openai_embedding, openai_embedding))
        
        results = cursor.fetchall()
        print(f"   ✓ Direct query succeeded: {len(results)} results")
        for r in results:
            print(f"     → {r['pattern_name']}: {r['distance']}")
            
    except Exception as e:
        print(f"   ✗ Direct query failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_embeddings()