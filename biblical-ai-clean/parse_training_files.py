#!/usr/bin/env python3
"""
Parse biblical interpretation training files into database format
"""

import os
import re
import json
import psycopg2
from psycopg2.extras import RealDictCursor
import openai
from dotenv import load_dotenv

def parse_training_file(file_path):
    """Parse a single training file into structured data"""
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract key sections using regex patterns
    pattern_data = {}
    
    # Extract title/example name
    title_match = re.search(r'Example #\d+: (.+?)(?:\n|METADATA)', content, re.DOTALL)
    if title_match:
        pattern_data['pattern_name'] = title_match.group(1).strip()
    
    # Extract metadata section
    metadata_match = re.search(r'METADATA & INDEXING(.+?)---', content, re.DOTALL)
    if metadata_match:
        metadata = metadata_match.group(1)
        
        # Extract primary category
        category_match = re.search(r'Primary Category: (.+)', metadata)
        if category_match:
            pattern_data['category'] = category_match.group(1).strip()
        
        # Extract how it reveals love
        love_match = re.search(r'How It Reveals Love Movement: (.+?)(?:\n|$)', metadata, re.DOTALL)
        if love_match:
            pattern_data['how_reveals_love'] = love_match.group(1).strip()
    
    # Extract OT passage
    ot_match = re.search(r'1\. OLD TESTAMENT PASSAGE(.+?)---', content, re.DOTALL)
    if ot_match:
        ot_content = ot_match.group(1)
        
        # Extract scripture reference
        ref_match = re.search(r'Scripture Reference: (.+)', ot_content)
        if ref_match:
            pattern_data['ot_reference'] = ref_match.group(1).strip()
        
        # Extract surface reading
        surface_match = re.search(r'Surface/Literal Reading: (.+?)(?:\n---|$)', ot_content, re.DOTALL)
        if surface_match:
            pattern_data['ot_surface_reading'] = surface_match.group(1).strip()
    
    # Extract NT fulfillment
    nt_match = re.search(r'4\. NEW TESTAMENT FULFILLMENT(.+?)---', content, re.DOTALL)
    if nt_match:
        nt_content = nt_match.group(1)
        
        # Extract scripture reference
        ref_match = re.search(r'Scripture Reference: (.+)', nt_content)
        if ref_match:
            pattern_data['nt_reference'] = ref_match.group(1).strip()
        
        # Extract how Christ fulfills
        fulfillment_match = re.search(r'How Christ Fulfills[:\s]*(.+?)(?:\n\n|---)', nt_content, re.DOTALL)
        if fulfillment_match:
            pattern_data['nt_fulfillment'] = fulfillment_match.group(1).strip()
    
    # Extract final interpretation
    final_match = re.search(r'7\. FINAL CHRISTOLOGICAL INTERPRETATION(.+?)---', content, re.DOTALL)
    if final_match:
        final_content = final_match.group(1)
        
        # Extract the Logos meaning
        logos_match = re.search(r'The Logos Meaning[:\s]*(.+?)(?:\nHow This Reveals|$)', final_content, re.DOTALL)
        if logos_match:
            pattern_data['christological_interpretation'] = logos_match.group(1).strip()
        
        # Extract spiritual meaning summary
        spiritual_match = re.search(r'(?:How This Reveals God\'s Love|The Spiritual Reality)[:\s]*(.+?)(?:\nAddresses|$)', final_content, re.DOTALL)
        if spiritual_match:
            pattern_data['spiritual_meaning'] = spiritual_match.group(1).strip()
    
    # Create short description for embedding
    pattern_data['short_description'] = f"Spiritual typology connecting {pattern_data.get('ot_reference', 'OT passage')} to Christ's fulfillment"
    
    # Extract cross-references (simplified)
    cross_ref_match = re.search(r'6\. SUPPORTING CROSS-REFERENCES(.+?)---', content, re.DOTALL)
    if cross_ref_match:
        cross_refs = []
        # Extract scripture references
        refs = re.findall(r'([A-Z][a-z]+ \d+:\d+(?:-\d+)?)', cross_ref_match.group(1))
        pattern_data['cross_references'] = refs[:10]  # Limit to first 10
    
    return pattern_data

def create_embedding_text(pattern_data):
    """Create text for embedding generation"""
    # Combine key elements for semantic search
    embedding_parts = []
    
    if pattern_data.get('pattern_name'):
        embedding_parts.append(pattern_data['pattern_name'])
    
    if pattern_data.get('ot_reference'):
        embedding_parts.append(pattern_data['ot_reference'])
    
    if pattern_data.get('spiritual_meaning'):
        # Use first sentence or first 200 chars
        spiritual = pattern_data['spiritual_meaning']
        first_sentence = spiritual.split('.')[0] + '.' if '.' in spiritual else spiritual[:200]
        embedding_parts.append(first_sentence)
    
    return ' '.join(embedding_parts)

def upload_patterns_to_database():
    """Parse all training files and upload to database"""
    
    load_dotenv()
    
    # Connect to database
    db = psycopg2.connect(os.getenv('DATABASE_URL'), cursor_factory=RealDictCursor)
    cursor = db.cursor()
    
    # Connect to OpenAI
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    print("=== UPLOADING TRAINING PATTERNS ===")
    
    # Clear existing test patterns
    print("Clearing existing patterns...")
    cursor.execute("DELETE FROM narrative_patterns")
    db.commit()
    
    # Find all training files
    training_files = []
    for file in os.listdir('.'):
        if file.startswith('example_') and file.endswith('.txt'):
            training_files.append(file)
    
    if not training_files:
        print("No training files found. Please name them example_01.txt, example_02.txt, etc.")
        return
    
    training_files.sort()  # Ensure consistent order
    
    print(f"Found {len(training_files)} training files")
    
    for i, file_path in enumerate(training_files, 1):
        print(f"\n{i}. Processing {file_path}...")
        
        try:
            # Parse the file
            pattern_data = parse_training_file(file_path)
            
            if not pattern_data.get('pattern_name'):
                print(f"   ⚠ Warning: Could not extract pattern name from {file_path}")
                continue
            
            print(f"   Pattern: {pattern_data['pattern_name']}")
            
            # Create embedding text
            embedding_text = create_embedding_text(pattern_data)
            print(f"   Embedding text: {embedding_text[:100]}...")
            
            # Generate embedding
            response = client.embeddings.create(
                input=embedding_text,
                model="text-embedding-3-small"
            )
            embedding = response.data[0].embedding
            embedding_str = '[' + ','.join(map(str, embedding)) + ']'
            
            # Insert into database
            cursor.execute("""
                INSERT INTO narrative_patterns (
                    pattern_name, short_description, ot_reference, nt_reference,
                    nt_fulfillment, christological_interpretation, spiritual_meaning,
                    how_reveals_love, cross_references, embedding
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
            """, (
                pattern_data.get('pattern_name'),
                pattern_data.get('short_description'),
                pattern_data.get('ot_reference'),
                pattern_data.get('nt_reference'),
                pattern_data.get('nt_fulfillment'),
                pattern_data.get('christological_interpretation'),
                pattern_data.get('spiritual_meaning'),
                pattern_data.get('how_reveals_love'),
                pattern_data.get('cross_references', []),
                embedding_str
            ))
            
            print(f"   ✓ Successfully uploaded")
            
        except Exception as e:
            print(f"   ✗ Error processing {file_path}: {e}")
            import traceback
            traceback.print_exc()
    
    db.commit()
    print(f"\n✅ Upload complete! Check your database.")

if __name__ == "__main__":
    upload_patterns_to_database()