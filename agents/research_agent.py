# agents/research_agent.py
import json, os
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import RESEARCH_PROMPT

def run_research_agent():
    print("🔍 Research Agent: Generating design rules ...")
    msgs = [
        {"role":"system","content":"You are the Research Agent. Return ONLY valid JSON. No extra text."},
        {"role":"user","content": RESEARCH_PROMPT}
    ]
    raw = llm_call(msgs, model="gemini-2.5-flash")
    parsed = safe_parse_json(raw)
    rules = parsed.get("design_rules", parsed) if isinstance(parsed, dict) else parsed
    OUT = os.path.join(os.path.dirname(__file__), "..", "data", "design_rules.json")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(rules, f, indent=4)
    print(f"✅ Wrote dynamically generated design rules to {OUT}")

if __name__ == "__main__":
    run_research_agent()
