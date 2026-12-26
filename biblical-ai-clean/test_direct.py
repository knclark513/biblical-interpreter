import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
cursor = db.cursor()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Get embedding
response = client.embeddings.create(input="What does the flood teach?", model="text-embedding-3-small")
query_embedding = response.data[0].embedding

# Format embedding as string (EXACTLY like agent does)
embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'

print(f"Embedding string length: {len(embedding_str)}")
print(f"First 100 chars: {embedding_str[:100]}")

# Use EXACT query from agent (with f-string)
query_sql = f"""
SELECT 
    pattern_id,
    pattern_name,
    ot_reference,
    nt_fulfillment,
    spiritual_meaning,
    how_reveals_love,
    1 - (embedding <=> '{embedding_str}'::vector) as similarity
FROM narrative_patterns
WHERE embedding IS NOT NULL
ORDER BY embedding <=> '{embedding_str}'::vector
LIMIT 3
"""

print("\nExecuting query...")
cursor.execute(query_sql)

patterns = cursor.fetchall()
print(f"\nRetrieved {len(patterns)} patterns:")
for p in patterns:
    print(f"  - {p['pattern_name']}: {p['similarity']:.2%}")