# agents/orchestrator.py

import json, os, random
import argparse

from agents.generator_agent import generate_problem
from agents.solver_agent_a import solve_a
from agents.solver_agent_b import solve_b
from agents.validator_agent import validate_answers
from agents.research_agent import run_research_agent
from agents.difficulty_agent import classify_difficulty


DATA = "data"
os.makedirs(DATA, exist_ok=True)

ALL_Q_PATH = os.path.join(DATA, "all_generated_questions.jsonl")
VALID_PATH = os.path.join(DATA, "validated_questions.json")
INVALID_PATH = os.path.join(DATA, "invalid_questions.json")
DESIGN_RULES = os.path.join(DATA, "design_rules.json")


# ---------------------------------------------------------
# CLI argument parser
# ---------------------------------------------------------
def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=5)
    parser.add_argument("--domain", type=str, default="ALL")
    return parser.parse_args()


# ---------------------------------------------------------
# MAIN RUN FUNCTION
# ---------------------------------------------------------
def run(target=5, domain="ALL"):

    print("=== Quant Problem Generator ===")

    # -----------------------------------------------------
    # STEP 1 — RESEARCH AGENT
    # -----------------------------------------------------
    print("\n=== Running Research Agent (LLM) ===")
    run_research_agent()
    print("✔ Research rules generated successfully.\n")

    # Load design rules
    if not os.path.exists(DESIGN_RULES):
        print("ERROR: design_rules.json missing.")
        return

    rules = json.load(open(DESIGN_RULES))
    template_domains = list(rules.get("templates", {}).keys())

    if not template_domains:
        print("ERROR: No valid templates found in research output!")
        return

    # Domain override (Streamlit passes full name)
    if domain != "ALL" and domain not in template_domains:
        print(f"[WARNING] Domain '{domain}' not found. Defaulting to ALL.")
        domain = "ALL"

    print(f"=== Generating {target} questions | Domain: {domain} ===")

    validated = []
    invalid = []

    # -----------------------------------------------------
    # GENERATION LOOP
    # -----------------------------------------------------
    for _ in range(target):

        # Choose domain
        dom = domain if domain != "ALL" else random.choice(template_domains)

        # Generate raw problem
        gen = generate_problem(dom, rules)

        # Difficulty tag BEFORE solvers
        diff = classify_difficulty(gen)
        gen["difficulty"] = diff.get("difficulty", "medium")
        gen["difficulty_reason"] = diff.get("reason", "auto")

        # If generator explicitly failed
        if gen.get("story_text") == "GENERATOR_FAILED_TO_PRODUCE_PROPER_OUTPUT":
            print("x INVALID: Generator failed to create valid question.")
            inv_obj = {"question": gen, "validation": {"final_validation": "invalid"}}
            invalid.append(inv_obj)

            # Log to all_generated
            with open(ALL_Q_PATH, "a") as f:
                f.write(json.dumps(inv_obj) + "\n")
            continue

        # Solve with A & B
        solver_A = solve_a(gen)
        solver_B = solve_b(gen)

        # Validate
        validation = validate_answers(gen, solver_A, solver_B)

        # Master log (always)
        master_entry = {
            "question": gen,
            "solver_a": solver_A,
            "solver_b": solver_B,
            "difficulty": gen["difficulty"],
            "validation": validation
        }
        with open(ALL_Q_PATH, "a") as f:
            f.write(json.dumps(master_entry) + "\n")

        # Valid or invalid?
        if validation.get("final_validation") == "valid":
            validated.append(master_entry)
            print("✓ VALID:", gen.get("id"))
        else:
            invalid.append(master_entry)
            print("x INVALID:", validation.get("reasoning", "Unknown reason"))

    # Save validated + invalid
    json.dump(validated, open(VALID_PATH, "w"), indent=2)
    json.dump(invalid, open(INVALID_PATH, "w"), indent=2)

    print("\n✔ Generation Complete!")
    print(f"   Valid:   {len(validated)} -> {VALID_PATH}")
    print(f"   Invalid: {len(invalid)} -> {INVALID_PATH}")
    print(f"   All: appended to {ALL_Q_PATH}")


# ---------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------
if __name__ == "__main__":
    args = parse_args()
    run(target=args.target, domain=args.domain)
