import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_A_PROMPT

def solve_a(q):
    msgs = [
        {
            "role": "system",
            "content": (
                "You are Solver A.\n"
                "You must solve the question algebraically.\n"
                "Return ONLY valid JSON.\n"
                "Answers may be numeric, text, units, phrases, ratios, or expressions.\n"
                "Your JSON MUST contain:\n"
                "{\n"
                '  "equation_model": "...",\n'
                '  "derivation": "...",\n'
                '  "answer": "...",\n'
                '  "confidence": 0.0 to 1.0\n'
                "}\n"
            )
        },
        {"role": "user", "content": SOLVER_A_PROMPT},
        {"role": "assistant", "content": json.dumps(q)}
    ]

    raw = llm_call(msgs, model="gemini-2.5-flash")
    obj = safe_parse_json(raw)

    # Ensure field name is "answer", not "numeric_answer"
    if "numeric_answer" in obj:
        obj["answer"] = obj["numeric_answer"]
        del obj["numeric_answer"]

    return obj
