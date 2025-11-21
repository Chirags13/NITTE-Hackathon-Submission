# agents/solver_agent_a.py
import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_A_PROMPT

def solve_a(q):
    msgs = [
        {"role": "system", "content": (
            "You are Solver A. Solve algebraically and return ONLY valid JSON.\n"
            "Return fields: equation_model, derivation, answer, confidence"
        )},
        {"role": "user", "content": SOLVER_A_PROMPT},
        {"role": "assistant", "content": json.dumps(q)}
    ]
    raw = llm_call(msgs, model="gemini-2.5-flash")
    obj = safe_parse_json(raw)
    if not isinstance(obj, dict):
        return {"equation_model": "", "derivation": "", "answer": "", "confidence": 0.0}
    # normalize numeric_answer -> answer
    if "numeric_answer" in obj and "answer" not in obj:
        obj["answer"] = obj.pop("numeric_answer")
    return obj
