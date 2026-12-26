#!/usr/bin/env python3
"""
Debug Vector Format Differences
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def debug_vector_format():
    load_dotenv()
    
    # Connect
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    
    print("=== VECTOR FORMAT COMPARISON ===")
    
    # Get database embedding format
    cursor.execute("SELECT pattern_name, embedding FROM narrative_patterns LIMIT 1")
    db_pattern = cursor.fetchone()
    
    db_embedding_str = db_pattern['embedding']
    print(f"\n1. Database Embedding:")
    print(f"   Pattern: {db_pattern['pattern_name']}")
    print(f"   Length: {len(db_embedding_str)} chars")
    print(f"   First 100 chars: {db_embedding_str[:100]}")
    print(f"   Last 100 chars: {db_embedding_str[-100:]}")
    
    # Get OpenAI embedding
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    response = client.embeddings.create(
        input="What does the flood teach?",
        model="text-embedding-3-small"
    )
    openai_embedding = response.data[0].embedding
    
    # Convert to our format
    our_vector_str = '[' + ','.join(f"{x:.10f}" for x in openai_embedding) + ']'
    print(f"\n2. Our Converted Format:")
    print(f"   Length: {len(our_vector_str)} chars")
    print(f"   First 100 chars: {our_vector_str[:100]}")
    print(f"   Last 100 chars: {our_vector_str[-100:]}")
    
    # Try to match the database precision
    high_precision_str = '[' + ','.join(f"{x:.15f}" for x in openai_embedding) + ']'
    print(f"\n3. High Precision Format:")
    print(f"   Length: {len(high_precision_str)} chars")
    print(f"   First 100 chars: {high_precision_str[:100]}")
    
    # Test each format in a query
    print(f"\n4. Testing Each Format:")
    
    formats = [
        ("Database format", db_embedding_str),
        ("Our format", our_vector_str),
        ("High precision", high_precision_str)
    ]
    
    for name, vector_str in formats:
        try:
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM narrative_patterns
                WHERE embedding <=> %s::vector < 2.0
            """, (vector_str,))
            
            result = cursor.fetchone()
            print(f"   {name}: ✓ Found {result['count']} patterns within distance 2.0")
            
        except Exception as e:
            print(f"   {name}: ✗ Error: {e}")
    
    # Test actual similarity search with each
    print(f"\n5. Testing Similarity Search:")
    
    for name, vector_str in formats[1:]:  # Skip database format (would match itself)
        try:
            cursor.execute("""
                SELECT pattern_name, embedding <=> %s::vector as distance
                FROM narrative_patterns
                ORDER BY embedding <=> %s::vector
                LIMIT 1
            """, (vector_str, vector_str))
            
            result = cursor.fetchone()
            print(f"   {name}: Closest pattern = '{result['pattern_name']}', distance = {result['distance']:.6f}")
            
        except Exception as e:
            print(f"   {name}: ✗ Error: {e}")

if __name__ == "__main__":
    debug_vector_format()