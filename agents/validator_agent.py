# agents/validator_agent.py
import json
from utils.helpers import llm_call, safe_parse_json

VALIDATOR_PROMPT = VALIDATOR_PROMPT = """
You are a robust and intelligent validation agent.

You receive:
- generator_answer: the correct answer from the generator
- solver_A_answer: Solver A output
- solver_B_answer: Solver B output

Your job is to determine if each solver matches the generator.

Be tolerant of COMMON variations:
- solver answers missing units if the numeric value matches
- solver answers containing extra explanation
- minor rounding differences (±1%)
- equivalent expressions (e.g., "15 hours" ≈ "15", "1/2" ≈ "0.5")
- case differences (KM/H vs km/h)
- formatting differences (spaces, commas)
- synonyms for text answers
  ("Cannot be determined" ≈ "Not determinable" ≈ "Indeterminate")
- ratio formatting differences ("3:5" ≈ "3/5")

Treat the following as a valid match:
- Numeric values within ±1% of the generator's numeric value
- Solver includes correct unit OR omits unit OR includes an unit that is extra which is correct according to the questions's context but that unit is not there in the other solver or the generated problem solution, but the number matches
- Solver expresses the same answer in different form

STRICTLY INVALID if:
- Solver outputs "A", "B", "C", "D" instead of real answer
- Solver answer is empty
- Solver answer contradicts the generator
- Solver uses WRONG unit type (km vs km/h, % vs number)
- Numeric value differs by more than ±1%

Return only JSON in this exact format:
{
  "match_A": true/false,
  "match_B": true/false,
  "final_validation": "valid" | "invalid",
  "reasoning": "Explain how you compared the answers."
}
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
