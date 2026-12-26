#!/usr/bin/env python3
"""
Generate embeddings for patterns that don't have them
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def generate_embeddings():
    # Connect
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    # Get patterns without embeddings
    cursor.execute("""
        SELECT pattern_id, pattern_name, ot_reference, nt_fulfillment,
               spiritual_meaning, how_reveals_love
        FROM narrative_patterns
        WHERE embedding IS NULL
    """)
    
    patterns = cursor.fetchall()
    print(f"Found {len(patterns)} patterns needing embeddings")
    
    for p in patterns:
        # Combine text
        text = f"""
        {p['pattern_name']}
        {p['ot_reference'] or ''}
        {p['nt_fulfillment'] or ''}
        {p['spiritual_meaning'] or ''}
        {p['how_reveals_love'] or ''}
        """.strip()
        
        print(f"Generating embedding for: {p['pattern_name']}")
        
        # Generate embedding
        response = client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        embedding = response.data[0].embedding
        
        # Update database
        cursor.execute("""
            UPDATE narrative_patterns 
            SET embedding = %s
            WHERE pattern_id = %s
        """, (embedding, p['pattern_id']))
        
        db.commit()
        print(f"✓ Updated pattern {p['pattern_id']}")
    
    print(f"\n✓ Generated embeddings for {len(patterns)} patterns")
    
    cursor.close()
    db.close()

if __name__ == "__main__":
    generate_embeddings()
