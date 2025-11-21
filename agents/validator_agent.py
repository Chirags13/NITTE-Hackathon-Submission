# agents/validator_agent.py
import json
from utils.helpers import llm_call, safe_parse_json

VALIDATOR_PROMPT = """
You are a strict validation agent.
Compare generator_answer, solver_A_answer, solver_B_answer.
Return only JSON:
{ "match_A": true/false, "match_B": true/false, "final_validation":"valid|invalid", "reasoning":"..." }
"""

def extract_correct_answer(generator_json):
    options = generator_json.get("options", {})
    correct = generator_json.get("correct_option", None)

    if not options or not correct:
        # if generator used flat "answer" key, use it
        if "answer" in generator_json:
            return generator_json.get("answer")
        return None

    if isinstance(options, dict):
        return options.get(correct)
    if isinstance(options, list):
        mapping = {"A":0,"B":1,"C":2,"D":3}
        idx = mapping.get(correct)
        if idx is not None and idx < len(options):
            return options[idx]
    return None

def validate_answers(generator_json, solver_a_json, solver_b_json):
    gen_ans = extract_correct_answer(generator_json)
    solA = solver_a_json.get("answer", "")
    solB = solver_b_json.get("answer", "")

    payload = {"generator_answer": gen_ans, "solver_A_answer": solA, "solver_B_answer": solB}

    msgs = [
        {"role": "system", "content": "Return ONLY valid JSON."},
        {"role": "user", "content": VALIDATOR_PROMPT},
        {"role": "assistant", "content": json.dumps(payload)}
    ]

    raw = llm_call(msgs, model="gemini-2.5-flash")
    parsed = safe_parse_json(raw)
    # fallback
    if not isinstance(parsed, dict):
        return {"match_A": False, "match_B": False, "final_validation": "invalid", "reasoning": "validator_failed"}
    return parsed
