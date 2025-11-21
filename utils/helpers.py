
import os, json
from dotenv import load_dotenv
load_dotenv()

from google import genai

GEMINI_API_KEY = os.getenv("AIzaSyCXIl0t4qpkY3qDIU5w6ddOYjBmbb-T29Y")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY missing.")

client = genai.Client(api_key="AIzaSyCXIl0t4qpkY3qDIU5w6ddOYjBmbb-T29Y")
def llm_call(messages, model="gemini-2.5-flash", temperature=0.0, max_tokens=800):
    prompt = ""
    for m in messages:
        prompt += f"{m['role'].upper()}: {m['content']}\n"

    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        generation_config={
            "temperature": temperature,
            "max_output_tokens": max_tokens,
            "response_mime_type": "application/json"
        }
    )
    return resp.text

def safe_parse_json(text):
    try:
        return json.loads(text)
    except:
        start=text.find("{"); end=text.rfind("}")
        cand=text[start:end+1]
        return json.loads(cand)

def is_close(a,b,rel_tol=1e-3,abs_tol=1e-2):
    try:
        a=float(a); b=float(b)
    except: return False
    return abs(a-b)<=max(rel_tol*max(abs(a),abs(b)),abs_tol)
