# Quick Start Guide - Building The Brain

## 🚀 Get The Brain Running in 10 Minutes

This is the fastest way to get your intelligent hiring brain working!

## Step 1: Get Your Tools Ready (5 minutes)

### 1. Install Python
- Go to: https://www.python.org/downloads/
- Click "Download Python" and install it

### 2. Install Graphiti
Open your command prompt/terminal and type:
```bash
pip install graphiti-core[openai]
```

### 3. Get a Database
- Go to: https://neo4j.com/cloud/platform/aura-graph-database/
- Create a free account
- Create a new database
- Save your connection details

### 4. Get OpenAI Access
- Go to: https://platform.openai.com/
- Create an account
- Get an API key
- Add some credits to your account

## Step 2: Set Up Your Information (2 minutes)

1. Open the file `config.py`
2. Replace these lines with your information:

```python
DATABASE_URL = "your-neo4j-url-here"
DATABASE_PASSWORD = "your-database-password"
OPENAI_API_KEY = "your-openai-api-key"
```

## Step 3: Test Everything (1 minute)

Run this command:
```bash
python test-setup.py
```

You should see: ✅ All tests passed!

## Step 4: Build The Brain (2 minutes)

Run this command:
```bash
python build-the-brain-simple.py
```

Watch it work! You'll see:
- 🧠 Building The Brain
- 📚 Teaching it about hiring
- 🧪 Testing that it works
- 🎉 SUCCESS!

## Step 5: Ask Questions!

Now you can ask The Brain questions like:
- "What skills should a Senior Engineer have?"
- "What are good interview questions?"
- "What are red flags to watch for?"

## 🆘 If Something Goes Wrong

### Common Issues:

**"Graphiti not found"**
- Run: `pip install graphiti-core[openai]`

**"Configuration not found"**
- Make sure `config.py` is in the same folder

**"Database connection failed"**
- Check your Neo4j URL and password
- Make sure your database is running

**"OpenAI connection failed"**
- Check your API key
- Make sure you have credits in your account

## 📁 Files You Need

- `config.py` - Your private information
- `build-the-brain-simple.py` - The main program
- `test-setup.py` - Test if everything works

## 🎯 What You Get

Once it's working, you have:
- ✅ An intelligent hiring knowledge system
- ✅ AI that understands hiring best practices
- ✅ A system that can answer hiring questions
- ✅ The foundation for your Zeko AI platform

## 🔄 Next Steps

1. Add more hiring knowledge to The Brain
2. Connect it to your Zeko system
3. Start using it for real hiring decisions
4. Teach it about your specific needs

---

**That's it!** In about 10 minutes, you'll have a working intelligent hiring brain that can help you make better hiring decisions. 