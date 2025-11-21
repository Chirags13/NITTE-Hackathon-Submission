# utils/helpers.py
import os, json
from dotenv import load_dotenv
load_dotenv('.env.local')

from google import genai

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY missing.")

client = genai.Client(api_key=GEMINI_API_KEY)

def llm_call(messages, model="gemini-2.5-flash", temperature=0.0, max_tokens=800):
    # Combine messages into one prompt (keeps compatibility with your current usage)
    prompt = ""
    for m in messages:
        role = m.get("role", "user").upper()
        content = m.get("content", "")
        prompt += f"{role}: {content}\n"
    resp = client.models.generate_content(model=model, contents=prompt)
    # resp.text is expected
    return getattr(resp, "text", str(resp))

def safe_parse_json(text: str):
    """
    Robust JSON extractor:
    - Remove code fences and markdown
    - Find the largest {...} block
    - Strip trailing commas
    - Return parsed dict or {'error':..., 'raw':...}
    """
    if text is None:
        return {"error": "no_text", "raw": ""}

    try:
        # remove common fences
        cleaned = text.replace("```json", "").replace("```", "").strip()
        # remove markdown quotes
        if cleaned.startswith(">"):
            cleaned = "\n".join([line.lstrip("> ").rstrip() for line in cleaned.splitlines()])

        # find first { and last } balancing
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return {"error": "invalid_json", "raw": cleaned}

        candidate = cleaned[start:end+1]

        # remove trailing commas before } or ]
        candidate = candidate.replace(",}", "}").replace(",]", "]")

        # try loading
        return json.loads(candidate)
    except Exception as e:
        return {"error": "invalid_json", "raw": text}
