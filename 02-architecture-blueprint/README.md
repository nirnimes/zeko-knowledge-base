# Building The Brain for Zeko AI

## What is This?

This is the code to build "The Brain" - the intelligent knowledge system that powers Zeko AI. Think of it like building a super-smart assistant that knows everything about hiring and can help you make better hiring decisions.

## What You Need (Like a Shopping List)

### 1. A Computer
- Any computer with internet
- Windows, Mac, or Linux

### 2. Python (The Language)
- Download from: https://www.python.org/downloads/
- Install it on your computer

### 3. A Database (Like a Filing Cabinet)
You need Neo4j - this is where we store all the hiring knowledge.

**Easiest Option: Free Cloud Database**
1. Go to: https://neo4j.com/cloud/platform/aura-graph-database/
2. Create a free account
3. Create a new database
4. Save these details:
   - Database URL (looks like: `neo4j+s://abc123.databases.neo4j.io`)
   - Username: `neo4j`
   - Password: (you create this)

### 4. AI Service (The Smart Part)
You need an OpenAI account:
1. Go to: https://platform.openai.com/
2. Create an account
3. Get an API key (looks like: `sk-abc123...`)
4. Add some money to your account (you'll need credits)

## Step-by-Step Instructions

### Step 1: Install the Tools
Open your computer's command prompt/terminal and type:

```bash
pip install graphiti-core[openai]
```

### Step 2: Set Up Your Information
1. Open the file called `config.py`
2. Fill in your information:
   - Replace `YOUR_NEO4J_URL_HERE` with your database URL
   - Replace `YOUR_PASSWORD_HERE` with your database password
   - Replace `YOUR_OPENAI_API_KEY_HERE` with your OpenAI API key

### Step 3: Run the Program
In your command prompt/terminal, type:

```bash
python build-the-brain-simple.py
```

### Step 4: Watch It Work!
The program will:
1. ✅ Check your setup
2. 🧠 Build The Brain
3. 📚 Teach it about hiring
4. 🧪 Test that it works
5. 🎉 Tell you it's ready!

## What The Brain Can Do

Once it's built, The Brain can answer questions like:
- "What skills should a Senior Engineer have?"
- "What are good interview questions for a Product Manager?"
- "What are red flags to watch for when hiring?"
- "What's the typical hiring process?"

## Troubleshooting

### If You Get Errors:

**"Missing required tools"**
- Run: `pip install graphiti-core[openai]`

**"Configuration file not found"**
- Make sure `config.py` is in the same folder as the program

**"Please set your DATABASE_URL"**
- Open `config.py` and fill in your database information

**"Please set your OPENAI_API_KEY"**
- Open `config.py` and add your OpenAI API key

**"Error creating The Brain"**
- Check your database connection and API keys
- Make sure your Neo4j database is running
- Make sure your OpenAI account has credits

## Files Explained

- `config.py` - Where you put your private information (API keys, passwords)
- `build-the-brain-simple.py` - The main program that builds The Brain
- `setup-guide.md` - Detailed setup instructions
- `build-the-brain.py` - Advanced version with more features

## Security Notes

⚠️ **IMPORTANT**: Never share your `config.py` file publicly! It contains your private API keys and passwords.

## Next Steps

Once The Brain is working:
1. Add more hiring knowledge to it
2. Connect it to your Zeko system
3. Start using it to make better hiring decisions
4. Teach it about your specific hiring needs

## Need Help?

If something doesn't work:
1. Check the error message
2. Make sure all your information is filled in correctly
3. Make sure your database and API keys are working
4. Ask for help with the specific error you're seeing

---

**Remember**: This is like building a smart assistant. It takes a little setup, but once it's working, it can help you make much better hiring decisions! 