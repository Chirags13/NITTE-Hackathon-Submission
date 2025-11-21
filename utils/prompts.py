RESEARCH_PROMPT = """
You are the RESEARCH AGENT. Produce a JSON object called "design_rules" that defines domain rules, templates, constraints, formulas, and distractor logic for a Quant Word Problem Generator.
Return ONLY JSON. No markdown. No extra text.
DOMAINS:
1. Time, Speed & Distance
2. Work & Time
3. Pipes & Cisterns
4. Profit, Loss & Discount
5. Mixtures & Ratio
6. Age-Based Problems
JSON FORMAT:
{
  "domains": [...],
  "subdomains": { domain: [...] },
  "templates": { domain: [ template_objects ] },
  "variable_constraints": { domain: {...} },
  "formula_sets": { domain: [...] },
  "impossible_conditions": { domain: [...] },
  "mcq_distractor_rules": [...]
}
TEMPLATE OBJECT FORMAT:
{
  "template_id": "id",
  "story_template": "text with placeholders {x}, {v1}, {t}, etc.",
  "variables": {
      "var": { "type": "int|float|percent|text", "min": x, "max": y }
  },
  "solution_logic": "short description"
}
SUBDOMAINS (SHORT LIST):

Time, Speed & Distance:
- Linear, Average Speed, Relative Speed, Trains, Boats/Streams, Circular Track, Variable Speeds

Work & Time:
- Combined Work, Efficiency Change, Joining/Leaving, Shifts, Breakdowns

Pipes & Cisterns:
- Inlet/Outlet, Leakage, Timed Opening/Closing, Variable Flow

Profit, Loss & Discount:
- CP/SP/MP %, Successive Discount, Dishonest Shopkeeper, Multiple Items, GST, Partnerships

Mixtures & Ratio:
- Simple Mix, Replacement, Repeated Replacement, Ratio Adjustment, Alligation

Age-Based Problems:
- Ratios, Difference, Past/Future, Family Ages, Average Age Change
IMPOSSIBLE CONDITIONS (SHORT):
- Negative/zero time, distance, age
- Impossible speeds/flows
- Leak > inflow
- Percent not in valid range
- Contradictory ages

FORMULA SETS (SHORT):
- TSD: d = s*t; relative speeds
- Work: rate = 1/time; combined rate
- Pipes: inflow - outflow
- Profit: SP = CP*(1+p/100); successive discounts
- Mixture: replacement formula, alligation
- Age: linear equations across years

MCQ DISTRACTOR RULES (SHORT):
- Arithmetic slips, swapped values, wrong percentage conversion, wrong ratio, wrong relative speed, wrong mixture replacement.

Return JSON ONLY:

{
  "design_rules": { ... }
}
"""

GENERATOR_PROMPT_TEMPLATE = """
You are a Quant MCQ generator. Generate a real world multiple-choice question (MCQ) based on the given domain and design rules. 
Return ONLY valid JSON with EXACT schema:
{
  "id":"string",
  "domain":"string",
  "story_text":"string",
  "options":{"A":"", "B":"", "C":"", "D":""},
  "correct_option":"A|B|C|D",
  "canonical_solution":"string",
  "generation_metadata": {"template_used":"", "variables_used":{}, "method":""}
}
NO markdown. NO extra text.
"""


SOLVER_A_PROMPT = """
Solve the question algebraically.

Return ONLY JSON with:
{
  "equation_model": "...",
  "derivation": "...",
  "answer": "...",
  "confidence": 0.0 to 1.0
}
"""

SOLVER_B_PROMPT = """
Solve the problem using a different method than Solver A:
- reverse reasoning
- brute-force testing
- plug-in verification
- elimination logic

Return ONLY JSON with:
{
  "method": "...",
  "steps": "...",
  "answer": "...",
  "confidence": 0.0 to 1.0
}
"""
