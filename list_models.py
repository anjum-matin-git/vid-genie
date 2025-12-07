import os
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env file from project root with override
env_path = Path("video-agent/.env").resolve()
load_dotenv(dotenv_path=env_path, override=True)

api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    print("❌ GOOGLE_API_KEY not found")
    exit(1)

genai.configure(api_key=api_key)

print("🔍 Listing available models...")
try:
    models = list(genai.list_models())
    veo_models = [m for m in models if "veo" in m.name.lower()]
    
    if veo_models:
        print("\n🎥 Found Veo Models:")
        for m in veo_models:
            print(f" - {m.name}")
    else:
        print("\n❌ No 'veo' models found in list (might be under a different name or permissions issue)")
        print("Listing all models just in case:")
        for m in models:
            print(f" - {m.name}")

except Exception as e:
    print(f"❌ Error listing models: {e}")

