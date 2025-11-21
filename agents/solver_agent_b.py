
import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_B_PROMPT

def solve_b(q):
    msgs=[
        {"role":"system","content":"Return ONLY JSON."},
        {"role":"user","content":SOLVER_B_PROMPT},
        {"role":"assistant","content":json.dumps(q)}
    ]
    raw=llm_call(msgs, model="gemini-2.5-flash")
    return safe_parse_json(raw)
