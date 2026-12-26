# Biblical AI Agent - Complete Rebuild Guide

## 🎯 What You Have
- ✅ Fresh directory: `biblical-ai-clean`
- ✅ Working `.env` file
- ✅ `biblical_agent_fresh.py` (basic version)
- ✅ PostgreSQL on port 5435
- ✅ Multi-turn conversations working perfectly!

## 📁 Files to Download

1. **schema_complete.sql** - Complete database schema with sample data
2. **biblical_agent_enhanced.py** - Full-featured agent (RAG + validation)
3. **requirements.txt** - Python dependencies
4. **pattern_importer.py** - Tool to import your training data

## 🚀 Setup Steps

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Create Database Schema
```powershell
Get-Content schema_complete.sql | docker exec -i biblical-postgres psql -U postgres -d biblical_agent
```

### Step 3: Verify Schema
```powershell
docker exec -it biblical-postgres psql -U postgres -d biblical_agent -c "\dt"
```

You should see:
- conversations
- interactions  
- narrative_patterns

### Step 4: Test Enhanced Agent
```powershell
# Interactive mode
python biblical_agent_enhanced.py --interactive

# Single query mode
python biblical_agent_enhanced.py "What does the flood teach?"

# Continue conversation
python biblical_agent_enhanced.py --session <UUID> "How does that relate to baptism?"
```

## 📊 Database Schema

### conversations
- Tracks multi-turn conversation sessions
- Each user gets unique conversation_id
- NO unique constraint issues!

### interactions
- Stores individual Q&A pairs
- Multiple interactions can share same conversation_id
- Includes patterns, scores, quality grades

### narrative_patterns
- Stores your biblical interpretation patterns
- Includes embeddings for semantic search
- Pre-loaded with 3 sample patterns

## 🎯 What's Working

✅ Multi-turn conversations
✅ Clean database architecture
✅ No phantom constraints
✅ Proper session management

## 🔧 What's Ready to Add

📚 RAG Pattern Retrieval (already coded in enhanced agent)
⚖️ Constitutional Validation (already coded in enhanced agent)  
🎯 Quality Scoring (already coded in enhanced agent)
📊 Pattern Analytics (ready to add)

## 📝 Import Your Training Data

Once you have your pattern data ready, use:
```powershell
python pattern_importer.py patterns.json
```

Or import manually:
```sql
INSERT INTO narrative_patterns (
    pattern_name, ot_reference, nt_fulfillment,
    spiritual_meaning, how_reveals_love
) VALUES (
    'Your Pattern Name',
    'OT Reference',
    'NT Fulfillment',
    'Spiritual Meaning',
    'How it Reveals Love'
);
```

## 🎉 Success Criteria

After setup, you should be able to:
1. ✅ Start conversations without errors
2. ✅ Ask follow-up questions with context
3. ✅ Retrieve relevant patterns via RAG
4. ✅ Get constitutional validation
5. ✅ See quality scores

## 💡 Pro Tips

- **Keep it simple**: Start with basic agent, add features incrementally
- **Test each piece**: Verify each component before moving to next
- **No phantom constraints**: Fresh names = fresh start!
- **Easy backups**: Just export with pg_dump

## 🆘 Troubleshooting

**Can't connect to database?**
```powershell
docker ps  # Verify container running
docker logs biblical-postgres  # Check for errors
```

**Import errors?**
```powershell
pip install --upgrade -r requirements.txt
```

**Need to start over?**
```powershell
# Drop and recreate tables
docker exec -it biblical-postgres psql -U postgres -d biblical_agent
DROP TABLE IF EXISTS interactions CASCADE;
DROP TABLE IF EXISTS conversations CASCADE;
DROP TABLE IF EXISTS narrative_patterns CASCADE;
\q

# Then re-run schema_complete.sql
```

## 🎯 Next Steps

1. ✅ Download all files
2. ✅ Run schema_complete.sql
3. ✅ Test biblical_agent_enhanced.py
4. ✅ Import your pattern data
5. ✅ Enjoy working multi-turn conversations!

---

**You've conquered the phantom constraint!** 🎊
