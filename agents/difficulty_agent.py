# agents/difficulty_agent.py
import json
from utils.helpers import llm_call, safe_parse_json

def classify_difficulty(question_obj):
    """
    Returns: {"difficulty":"easy|medium|hard", "reason":"..."}
    """

    system = (
        "You are a Difficulty Classifier. Classify the difficulty of this quantitative MCQ as easy, medium or hard.\n"
        "Definitions:\n"
        "- easy: single formula or 1 arithmetic step\n"
        "- medium: 2 steps or requires combining 2 concepts\n"
        "- hard: multi-step reasoning, interpretation, multi-concept\n"
        "Return ONLY valid JSON: {\"difficulty\":\"easy|medium|hard\",\"reason\":\"...\"}"
    )

    msgs = [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps({"question": question_obj})}
    ]

    raw = llm_call(msgs, model="gemini-2.5-flash")
    parsed = safe_parse_json(raw)

    if not isinstance(parsed, dict) or "difficulty" not in parsed:
        return {"difficulty": "medium", "reason": "fallback due to invalid classifier output"}
    return parsed
