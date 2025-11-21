import json
from utils.helpers import llm_call, safe_parse_json

VALIDATOR_PROMPT = """
You are a strict validation agent.

You compare:
1. The correct answer from the generator.
2. Solver A's answer.
3. Solver B's answer.

Answers may be numeric OR text OR units OR ratios OR expressions.

Two answers match if they MEAN the same.

Return only JSON:
{
  "match_A": true/false,
  "match_B": true/false,
  "final_validation": "valid" or "invalid",
  "reasoning": "..."
}
"""

def extract_correct_answer(generator_json):
    """
    Supports:
    - options as dict
    - options as list
    """
    options = generator_json.get("options", {})
    correct = generator_json.get("correct_option", None)

    if not options or not correct:
        return None  # fail safe

    # Case 1: options is a dict
    if isinstance(options, dict):
        return options.get(correct)

    # Case 2: options is a list → map A,B,C,D to list indices
    if isinstance(options, list):
        mapping = {"A":0,"B":1,"C":2,"D":3}
        idx = mapping.get(correct)
        if idx is not None and idx < len(options):
            return options[idx]

    return None  # fallback


def validate_answers(generator_json, solver_a_json, solver_b_json):
    gen_ans = extract_correct_answer(generator_json)

    solA = solver_a_json.get("answer", "")
    solB = solver_b_json.get("answer", "")

    payload = {
        "generator_answer": gen_ans,
        "solver_A_answer": solA,
        "solver_B_answer": solB
    }

    msgs = [
        {"role": "system", "content": "Return ONLY JSON."},
        {"role": "user", "content": VALIDATOR_PROMPT},
        {"role": "assistant", "content": json.dumps(payload)}
    ]

    raw = llm_call(msgs, model="gemini-2.0-flash")
    return safe_parse_json(raw)
