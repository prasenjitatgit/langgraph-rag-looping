"""Quick script to check and test Groq API key."""

from dotenv import load_dotenv
import os
import sys

load_dotenv()

def check_api_key():
    """Check if Groq API key is set and valid."""
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        print("GROQ_API_KEY not set. Add it to .env (see https://console.groq.com/)")
        return False
    if api_key.startswith('your_groq') or api_key.startswith('your_'):
        print("GROQ_API_KEY looks like a placeholder. Replace with real key in .env")
        return False
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=10
        )
        print("GROQ_API_KEY is valid.")
        return True
    except Exception as e:
        if "401" in str(e) or "invalid_api_key" in str(e).lower():
            print("GROQ_API_KEY is invalid. Get a key from https://console.groq.com/")
        else:
            print(f"Error: {e}")
        return False


if __name__ == "__main__":
    success = check_api_key()
    sys.exit(0 if success else 1)



