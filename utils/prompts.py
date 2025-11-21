
GENERATOR_PROMPT_TEMPLATE = """
Generate ONE quantitative word problem.

Requirements:
- Include real-world scenario.
- Provide 4 MCQ options (A-D).
- Answers may be numeric OR text OR expressions (e.g., "2.5 hours", "8 km upstream", "ratio 3:5").
- Include:
    id
    domain
    story_text
    options
    correct_option
    canonical_solution
    generation_metadata
Return ONLY JSON.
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
