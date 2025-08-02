# Setting Up The Brain - Simple Guide

## What You Need (Like a Shopping List)

### 1. Your Computer
- Any computer with internet connection
- Windows, Mac, or Linux (any is fine)

### 2. Python (The Language Our Tools Speak)
- Download from: https://www.python.org/downloads/
- Click "Download Python" and install it
- This is like installing a new language on your computer

### 3. A Database (Our Filing Cabinet)
We need Neo4j - this is where we'll store all our hiring knowledge.

**Option A: Free Cloud Database (Easiest)**
1. Go to https://neo4j.com/cloud/platform/aura-graph-database/
2. Create a free account
3. Create a new database
4. Save these details (you'll need them):
   - Database URL (looks like: `neo4j+s://abc123.databases.neo4j.io`)
   - Username (usually `neo4j`)
   - Password (you create this)

**Option B: Local Database (More Control)**
1. Download Neo4j Desktop from https://neo4j.com/download/
2. Install and create a new database
3. Save the connection details

### 4. AI Services (The Smart Part)
You'll need at least one of these:

**Option A: OpenAI (Easiest to Start)**
1. Go to https://platform.openai.com/
2. Create an account
3. Get an API key (looks like: `sk-abc123...`)
4. Add money to your account (you'll need some credits)

**Option B: Local AI (No API Keys Needed)**
1. Install Ollama from https://ollama.ai/
2. Download a model: `ollama pull deepseek-r1:7b`
3. This runs AI on your computer (slower but private)

## Step-by-Step Installation

### Step 1: Install Python Tools
Open your computer's command prompt/terminal and type these commands one by one:

```bash
# Install the main tool we need
pip install graphiti-core

# If you want to use OpenAI
pip install "graphiti-core[openai]"

# If you want to use local AI
pip install "graphiti-core[ollama]"
```

### Step 2: Test Your Setup
Create a file called `test_setup.py` and put this in it:

```python
# This is a simple test to make sure everything works
from graphiti_core import Graphiti

print("✅ Graphiti is installed correctly!")
print("Next step: Set up your database and API keys")
```

Run it with: `python test_setup.py`

## What You'll Need to Provide

### Database Credentials
You'll need to tell me:
- Your Neo4j database URL
- Your database username
- Your database password

### API Keys (if using cloud AI)
You'll need to tell me:
- Your OpenAI API key (if using OpenAI)
- Or your Azure API key (if using Azure)
- Or your Google API key (if using Google)

**Important**: Never share these keys publicly! They're like passwords.

## Next Steps
Once you have these set up, we can start building The Brain! The next guide will show you how to:
1. Connect to your database
2. Set up the AI services
3. Start teaching The Brain about hiring
4. Test that it's working

## Need Help?
If any of these steps don't work, let me know:
- What step you're on
- What error message you see
- What type of computer you're using

I'll help you troubleshoot! 