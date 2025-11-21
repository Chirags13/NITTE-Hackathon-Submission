
GENERATOR_PROMPT_TEMPLATE = "Return ONLY JSON with fields id,domain,story_text,options,correct_option,canonical_solution,generation_metadata."

SOLVER_A_PROMPT = "Solve algebraically. Return JSON: equation_model, derivation, numeric_answer, confidence."

SOLVER_B_PROMPT = "Solve using verification / brute force. Return JSON: method, steps, numeric_answer, confidence."
