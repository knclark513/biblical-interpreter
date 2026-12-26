import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
cursor = db.cursor()

# Test 1: Can we get patterns at all?
print("Test 1: Basic SELECT")
cursor.execute("SELECT pattern_id, pattern_name FROM narrative_patterns")
patterns = cursor.fetchall()
print(f"Found {len(patterns)} patterns")
for p in patterns:
    print(f"  - {p['pattern_name']}")

# Test 2: Can we check embeddings?
print("\nTest 2: Check embeddings")
cursor.execute("SELECT pattern_id, pattern_name, embedding IS NOT NULL as has_emb, array_length(embedding::real[], 1) as dim FROM narrative_patterns")
patterns = cursor.fetchall()
for p in patterns:
    print(f"  - {p['pattern_name']}: embedding={p['has_emb']}, dim={p['dim']}")

# Test 3: Try vector comparison with a dummy vector
print("\nTest 3: Try vector similarity (dummy vector)")
dummy = '[' + ','.join(['0.1'] * 1536) + ']'
try:
    cursor.execute(f"""
        SELECT pattern_id, pattern_name, 
               embedding <=> '{dummy}'::vector as distance
        FROM narrative_patterns
        WHERE embedding IS NOT NULL
        LIMIT 3
    """)
    patterns = cursor.fetchall()
    print(f"Found {len(patterns)} patterns with distances")
    for p in patterns:
        print(f"  - {p['pattern_name']}: distance={p['distance']}")
except Exception as e:
    print(f"Error: {e}")