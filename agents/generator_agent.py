
import json, uuid
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import GENERATOR_PROMPT_TEMPLATE

def generate_problem(domain="any"):
    msgs=[
        {"role":"system","content":"Return ONLY valid JSON."},
        {"role":"user","content":GENERATOR_PROMPT_TEMPLATE},
        {"role":"user","content":f"Domain: {domain}"}
    ]
    raw = llm_call(msgs, model="gemini-2.5-flash")
    obj = safe_parse_json(raw)
    if "id" not in obj: obj["id"]=str(uuid.uuid4())[:8]
    return obj
