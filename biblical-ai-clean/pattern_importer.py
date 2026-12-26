#!/usr/bin/env python3
"""
Pattern Importer - Import biblical patterns with embeddings
"""

import os
import json
import argparse
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def _build_db_connection():
    """
    Connect to database — supports both local dev and Cloud Run (Cloud SQL Unix socket).
    Set CLOUD_SQL_CONNECTION_NAME env var when running against Cloud SQL.
    """
    cloud_sql_conn = os.getenv('CLOUD_SQL_CONNECTION_NAME')
    if cloud_sql_conn:
        return psycopg2.connect(
            dbname=os.getenv('DB_NAME', 'biblical_agent'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', ''),
            host=f"/cloudsql/{cloud_sql_conn}",
            cursor_factory=RealDictCursor
        )
    else:
        return psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)


def generate_embedding(text: str, client: OpenAI) -> list:
    """Generate embedding for pattern text"""
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    return response.data[0].embedding

def import_pattern(cursor, pattern: dict, client: OpenAI):
    """Import a single pattern with embedding"""
    try:
        # Combine text for embedding
        text_for_embedding = f"""
        {pattern.get('pattern_name', '')}
        {pattern.get('short_description', '')}
        {pattern.get('ot_reference', '')}
        {pattern.get('nt_reference', '')}
        {pattern.get('nt_fulfillment', '')}
        {pattern.get('christological_interpretation', '')}
        {pattern.get('spiritual_meaning', '')}
        {pattern.get('how_reveals_love', '')}
        """.strip()
        
        # Generate embedding
        print(f"Generating embedding for: {pattern.get('pattern_name', 'Unknown')}")
        embedding = generate_embedding(text_for_embedding, client)
        
        print(f"  Generated {len(embedding)} dimensions")
        
        # Convert to string format for database
        embedding_str = '[' + ','.join(map(str, embedding)) + ']'
        
        print(f"  Embedding string length: {len(embedding_str)}")
        
        # Insert into database
        print(f"  Inserting into database...")
        cursor.execute("""
            INSERT INTO narrative_patterns (
                pattern_name, short_description, ot_reference, nt_reference,
                nt_fulfillment, christological_interpretation, spiritual_meaning,
                how_reveals_love, cross_references, embedding
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
            RETURNING pattern_id
        """, (
            pattern.get('pattern_name'),
            pattern.get('short_description'),
            pattern.get('ot_reference'),
            pattern.get('nt_reference'),
            pattern.get('nt_fulfillment'),
            pattern.get('christological_interpretation'),
            pattern.get('spiritual_meaning'),
            pattern.get('how_reveals_love'),
            pattern.get('cross_references', []),
            embedding_str
        ))
        
        result = cursor.fetchone()
        if result is None:
            print(f"  ✗ INSERT returned no rows - database rejected the insert!")
            return None
            
        pattern_id = result['pattern_id']
        print(f"✓ Imported pattern ID {pattern_id}")
        return pattern_id
        
    except Exception as e:
        print(f"✗ Error importing pattern: {e}")
        import traceback
        traceback.print_exc()
        raise

def import_from_json(filepath: str):
    """Import patterns from JSON file"""
    print(f"Loading patterns from {filepath}...")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    patterns = data if isinstance(data, list) else [data]
    
    # Connect to database (local or Cloud SQL)
    db = _build_db_connection()
    cursor = db.cursor()
    
    # Initialize OpenAI client
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print(f"Importing {len(patterns)} patterns...")
    
    imported = 0
    for pattern in patterns:
        try:
            import_pattern(cursor, pattern, client)
            db.commit()
            imported += 1
        except Exception as e:
            print(f"✗ Error importing pattern: {e}")
            db.rollback()
    
    print(f"\n✓ Successfully imported {imported}/{len(patterns)} patterns")
    
    cursor.close()
    db.close()

def import_from_csv(filepath: str):
    """Import patterns from CSV file"""
    import csv
    
    print(f"Loading patterns from {filepath}...")
    
    patterns = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        patterns = list(reader)
    
    # Connect to database (local or Cloud SQL)
    db = _build_db_connection()
    cursor = db.cursor()
    
    # Initialize OpenAI client
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print(f"Importing {len(patterns)} patterns...")
    
    imported = 0
    for pattern in patterns:
        try:
            import_pattern(cursor, pattern, client)
            db.commit()
            imported += 1
        except Exception as e:
            print(f"✗ Error importing pattern: {e}")
            db.rollback()
    
    print(f"\n✓ Successfully imported {imported}/{len(patterns)} patterns")
    
    cursor.close()
    db.close()

def create_sample_json():
    """Create a sample JSON template"""
    sample = [
        {
            "pattern_name": "Your Pattern Name",
            "short_description": "Brief description",
            "ot_reference": "OT passage reference",
            "nt_reference": "NT passage reference",
            "nt_fulfillment": "How NT fulfills OT",
            "christological_interpretation": "How it points to Christ",
            "spiritual_meaning": "Spiritual significance",
            "how_reveals_love": "How it reveals God's love",
            "cross_references": ["Reference 1", "Reference 2"]
        }
    ]
    
    with open('pattern_template.json', 'w', encoding='utf-8') as f:
        json.dump(sample, f, indent=2)
    
    print("✓ Created pattern_template.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import biblical patterns")
    parser.add_argument('file', nargs='?', help='JSON or CSV file to import')
    parser.add_argument('--template', action='store_true', help='Create sample template')
    
    args = parser.parse_args()
    
    if args.template:
        create_sample_json()
    elif args.file:
        if args.file.endswith('.json'):
            import_from_json(args.file)
        elif args.file.endswith('.csv'):
            import_from_csv(args.file)
        else:
            print("Error: File must be .json or .csv")
    else:
        parser.print_help()
