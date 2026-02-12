# Fix: Groq API Authentication Error

## Error Message
```
groq.AuthenticationError: Error code: 401 - {'error': {'message': 'Invalid API Key', 'type': 'invalid_request_error', 'code': 'invalid_api_key'}}
```

## Problem
The Groq API key is either:
1. **Not set** in the `.env` file
2. **Invalid or incorrect**
3. **Not being loaded** properly

## Solutions

### Solution 1: Check and Set API Key in .env File

1. **Check if .env file exists:**
   ```bash
   ls -la .env
   ```

2. **If .env doesn't exist, create it:**
   ```bash
   cp config.example.env .env
   ```

3. **Edit .env file and add your Groq API key:**
   ```bash
   # Open in your editor
   nano .env
   # or
   code .env
   ```

4. **Make sure it contains:**
   ```env
   GROQ_API_KEY=your_actual_groq_api_key_here
   LLM_MODEL=llama-3.3-70b-versatile
   ```

5. **Get your Groq API key:**
   - Go to: https://console.groq.com/
   - Sign up or log in
   - Navigate to API Keys section
   - Create a new API key or copy existing one
   - Paste it in your `.env` file

### Solution 2: Verify API Key is Loaded

Test if the API key is being loaded correctly:

```bash
source .venv/bin/activate
python3 -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key:', 'SET' if os.getenv('GROQ_API_KEY') else 'NOT SET')"
```

### Solution 3: Quick Fix Script

Run this to check your setup:

```bash
source .venv/bin/activate
python3 << 'EOF'
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv('GROQ_API_KEY')

if not api_key:
    print("❌ GROQ_API_KEY is not set in .env file")
    print("\nTo fix:")
    print("1. Create/edit .env file")
    print("2. Add: GROQ_API_KEY=your_key_here")
    print("3. Get your key from: https://console.groq.com/")
else:
    print(f"✓ GROQ_API_KEY is set (length: {len(api_key)})")
    print(f"  First 10 chars: {api_key[:10]}...")
    print("\nIf you still get errors, verify the key is correct at:")
    print("https://console.groq.com/")
EOF
```

### Solution 4: Common Issues

#### Issue: API Key has extra spaces
**Fix:** Remove any spaces around the key in .env file
```env
# Wrong
GROQ_API_KEY= gsk_xxxxx 

# Correct
GROQ_API_KEY=gsk_xxxxx
```

#### Issue: Using wrong variable name
**Fix:** Make sure it's `GROQ_API_KEY` not `OPENAI_API_KEY` or `GROQ_KEY`
```env
# Wrong
OPENAI_API_KEY=gsk_xxxxx
GROQ_KEY=gsk_xxxxx

# Correct
GROQ_API_KEY=gsk_xxxxx
```

#### Issue: .env file not in project root
**Fix:** Make sure .env is in the same directory as the script
```bash
# Check location
pwd
ls -la .env
```

### Solution 5: Test API Key Directly

Test if your API key works:

```bash
source .venv/bin/activate
python3 << 'EOF'
from dotenv import load_dotenv
import os
from groq import Groq

load_dotenv()
api_key = os.getenv('GROQ_API_KEY')

if not api_key:
    print("❌ API key not found")
else:
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        print("✓ API key is valid!")
        print(f"  Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ API key is invalid: {e}")
        print("\nGet a new key from: https://console.groq.com/")
EOF
```

## Step-by-Step Fix

1. **Get your Groq API key:**
   - Visit: https://console.groq.com/
   - Sign up/login
   - Go to API Keys
   - Create new key or copy existing

2. **Update .env file:**
   ```bash
   # Edit .env file
   nano .env
   ```
   
   Add/update:
   ```env
   GROQ_API_KEY=gsk_your_actual_key_here
   ```

3. **Verify:**
   ```bash
   source .venv/bin/activate
   python3 -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Key set:', bool(os.getenv('GROQ_API_KEY')))"
   ```

4. **Run again:**
   ```bash
   python3 example_langgraph.py
   ```

## Still Having Issues?

1. **Check Groq API status:** https://status.groq.com/
2. **Verify key format:** Should start with `gsk_`
3. **Check key permissions:** Make sure key has access to the model
4. **Try regenerating key:** Create a new API key in Groq console

## Quick Command to Fix Everything

```bash
# 1. Check if .env exists
if [ ! -f .env ]; then
    cp config.example.env .env
    echo "Created .env file - please add your GROQ_API_KEY"
fi

# 2. Check API key
source .venv/bin/activate
python3 -c "from dotenv import load_dotenv; import os; load_dotenv(); key=os.getenv('GROQ_API_KEY'); print('API Key:', 'SET ✓' if key else 'NOT SET ✗ - Add GROQ_API_KEY to .env')"
```



