#!/usr/bin/env python3
"""
Generate embeddings with PROPER vector format
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def regenerate_all_embeddings():
    # Connect
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== REGENERATING ALL EMBEDDINGS ===")
    
    # Get ALL patterns (we'll regenerate everything)
    cursor.execute("""
        SELECT pattern_id, pattern_name, ot_reference, nt_fulfillment,
               spiritual_meaning, how_reveals_love
        FROM narrative_patterns
    """)
    
    patterns = cursor.fetchall()
    print(f"Found {len(patterns)} patterns to regenerate\n")
    
    for p in patterns:
        # Combine text (same as before)
        text = f"""
        {p['pattern_name']}
        {p['ot_reference'] or ''}
        {p['nt_fulfillment'] or ''}
        {p['spiritual_meaning'] or ''}
        {p['how_reveals_love'] or ''}
        """.strip()
        
        print(f"Processing: {p['pattern_name']}")
        print(f"  Text: {text[:100]}...")
        
        # Generate embedding
        response = client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        embedding = response.data[0].embedding
        
        print(f"  Generated {len(embedding)} dimensions")
        
        # 🔧 FIX: Convert to proper string format
        embedding_str = '[' + ','.join(map(str, embedding)) + ']'
        
        print(f"  String length: {len(embedding_str)}")
        
        # Update database with STRING, not list
        cursor.execute("""
            UPDATE narrative_patterns 
            SET embedding = %s::vector
            WHERE pattern_id = %s
        """, (embedding_str, p['pattern_id']))
        
        db.commit()
        print(f"  ✓ Updated pattern {p['pattern_id']}\n")
    
    print(f"✓ Regenerated embeddings for {len(patterns)} patterns")
    
    # Verify dimensions
    print("\n=== VERIFICATION ===")
    cursor.execute("""
        SELECT pattern_name, array_length(embedding::real[], 1) as dims
        FROM narrative_patterns
    """)
    
    results = cursor.fetchall()
    for r in results:
        print(f"  {r['pattern_name']}: {r['dims']} dimensions")
    
    cursor.close()
    db.close()

if __name__ == "__main__":
    print("⚠️  WARNING: This will regenerate ALL embeddings!")
    response = input("Continue? (yes/no): ")
    
    if response.lower() == 'yes':
        regenerate_all_embeddings()
    else:
        print("Cancelled.")
