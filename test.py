import os
from dotenv import load_dotenv
load_dotenv('.env.local')
print(os.getenv("GEMINI_API_KEY"))


print("Loaded key:", os.getenv("GEMINI_API_KEY"))
