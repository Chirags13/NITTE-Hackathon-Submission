import os, json
from dotenv import load_dotenv
load_dotenv('.env.local')

from google import genai

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY missing.")

client = genai.Client(api_key=GEMINI_API_KEY)

def llm_call(messages, model="gemini-2.5-flash", temperature=0.0, max_tokens=800):
    # Combine messages into one prompt
    prompt = ""
    for m in messages:
        prompt += f"{m['role'].upper()}: {m['content']}\n"

    # New SDK signature (v0.5+)
    resp = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return resp.text


def safe_parse_json(text):
    try:
        return json.loads(text)
    except:
        start = text.find("{")
        end = text.rfind("}")
        return json.loads(text[start:end+1])

def is_close(a, b, rel_tol=1e-3, abs_tol=1e-2):
    try:
        a = float(a)
        b = float(b)
    except:
        return False
    return abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)
