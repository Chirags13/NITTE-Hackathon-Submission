import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_B_PROMPT

def solve_b(q):
    msgs = [
        {
            "role": "system",
            "content": (
                "You are Solver B.\n"
                "You MUST solve the question using a *different* method from Solver A:\n"
                "- reverse reasoning\n"
                "- unit checking\n"
                "- brute-force numeric substitution\n"
                "- logical elimination\n"
                "Return ONLY valid JSON.\n"
                "Answers may be numeric, text, units, expressions, or ratios.\n"
                "Your JSON MUST contain:\n"
                "{\n"
                '  "method": "...",\n'
                '  "steps": "...",\n'
                '  "answer": "...",\n'
                '  "confidence": 0.0 to 1.0\n'
                "}\n"
            )
        },
        {"role": "user", "content": SOLVER_B_PROMPT},
        {"role": "assistant", "content": json.dumps(q)}
    ]

    # Use gemini-2.0-flash (working model)
    raw = llm_call(msgs, model="gemini-2.5-flash")

    obj = safe_parse_json(raw)

    # If Gemini accidentally outputs numeric_answer, fix it
    if "numeric_answer" in obj:
        obj["answer"] = obj["numeric_answer"]
        del obj["numeric_answer"]

    return obj
