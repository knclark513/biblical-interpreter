import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv
from pgvector.psycopg2 import register_vector

load_dotenv()

db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
cursor = db.cursor()

# Register pgvector type
register_vector(db)

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Get embedding
response = client.embeddings.create(input="What does the flood teach?", model="text-embedding-3-small")
query_embedding = response.data[0].embedding

print(f"Embedding has {len(query_embedding)} dimensions")

# Now use proper parameter binding
cursor.execute("""
    SELECT 
        pattern_id,
        pattern_name,
        1 - (embedding <=> %s::vector) as similarity
    FROM narrative_patterns
    WHERE embedding IS NOT NULL
    ORDER BY embedding <=> %s::vector
    LIMIT 3
""", (query_embedding, query_embedding))

patterns = cursor.fetchall()
print(f"\nRetrieved {len(patterns)} patterns:")
for p in patterns:
    print(f"  - {p['pattern_name']}: {p['similarity']:.2%}")