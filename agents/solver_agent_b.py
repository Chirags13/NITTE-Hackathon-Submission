# agents/solver_agent_b.py
import json
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import SOLVER_B_PROMPT

def solve_b(q):
    schema = {
        "method": "string",
        "steps": "string",
        "answer": "string",
        "confidence": "number"
    }

    msgs = [
        {
            "role": "system",
            "content": (
                "You are Solver B. Solve the problem using a DIFFERENT method than Solver A.\n"
                "- Use logical elimination, unit checking, reverse reasoning, or substitution.\n"
                "- DO NOT output letters like 'A', 'B', 'C'.\n"
                "- DO NOT return option labels. RETURN THE ACTUAL FINAL ANSWER.\n"
                "- ALWAYS include units (km/h, liters, years, hours, % etc.) if present.\n\n"
                "Return ONLY VALID JSON in this exact schema:\n"
                "{\n"
                "  \"method\": \"...\",\n"
                "  \"steps\": \"...\",\n"
                "  \"answer\": \"...\",\n"
                "  \"confidence\": 0.0-1.0\n"
                "}\n"
            )
        },
        {"role": "user", "content": SOLVER_B_PROMPT},
        {"role": "assistant", "content": json.dumps(q)}
    ]

    raw = llm_call(msgs, model="gemini-2.5-flash")
    obj = safe_parse_json(raw)

    # fallback protection
    if not obj or not isinstance(obj, dict):
        return {
            "method": "fallback",
            "steps": "LLM returned invalid JSON",
            "answer": "",
            "confidence": 0.0
        }

    # sanity fix
    if "answer" not in obj or obj["answer"] in ["", None]:
        obj["answer"] = ""

    if "confidence" not in obj:
        obj["confidence"] = 0.0

    return obj
