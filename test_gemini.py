import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

try:
    resp = client.models.generate_content(model=model, contents="Reply with exactly: key works")
    print("OK with model", model, "->", resp.text)
except Exception as e:
    print("Failed with model", model)
    print(e)
    print("\nFlash models available to your key:")
    for m in client.models.list():
        if "flash" in m.name.lower():
            print(" ", m.name)