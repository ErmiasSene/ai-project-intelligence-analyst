from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key or api_key == "xxxx":
    print("❌ ERROR: GROQ_API_KEY is missing or invalid in your .env file!")
else:
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    try:
        models = client.models.list()
        print(f"✅ API Key is valid! You have access to {len(models.data)} models:")
        print("-" * 40)
        for m in models.data:
            print(f"  ✔ {m.id}")
        print("-" * 40)
        print("Copy ONE of the model IDs above and paste it into your .env file as GROQ_MODEL=...")
    except Exception as e:
        print(f"❌ API Key is invalid, expired, or has no access. Error: {e}")