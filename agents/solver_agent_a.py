
import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_A_PROMPT

def solve_a(q):
    msgs=[
        {"role":"system","content":"Return ONLY JSON."},
        {"role":"user","content":SOLVER_A_PROMPT},
        {"role":"assistant","content":json.dumps(q)}
    ]
    raw=llm_call(msgs, model="gemini-2.5-flash-thinking")
    return safe_parse_json(raw)
