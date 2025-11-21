# agents/orchestrator.py
import json, os, random
from agents.generator_agent import generate_problem
from agents.solver_agent_a import solve_a
from agents.solver_agent_b import solve_b
from agents.validator_agent import validate_answers
from agents.research_agent import run_research_agent
from agents.difficulty_agent import classify_difficulty

DATA = "data"
ALL_Q_PATH = os.path.join(DATA, "all_generated_questions.jsonl")
os.makedirs(DATA, exist_ok=True)

def run():
    print("=== Quant Problem Generator ===")

    # 1. Research agent
    print("\n=== Running Research Agent (LLM) ===")
    run_research_agent()
    print("✔ Research rules generated successfully.\n")

    # 2. Load design rules
    rules_path = os.path.join(DATA, "design_rules.json")
    if not os.path.exists(rules_path):
        print("ERROR: design_rules.json not found!")
        return
    rules = json.load(open(rules_path))

    # collect domains from rules (ensure keys)
    template_domains = list(rules.get("templates", {}).keys())
    if not template_domains:
        print("ERROR: no templates found in design_rules.json")
        return

    # user inputs
    try:
        target = int(input("How many questions do you want to generate? ").strip())
        if target <= 0:
            raise ValueError
    except:
        print("Invalid number. Defaulting to 5.")
        target = 5

    # dynamic domain menu
    print("\nSelect a domain from the dynamically generated list:")
    print(" 1. ALL (Random from all topics)")
    for idx, dom in enumerate(template_domains, start=2):
        print(f" {idx}. {dom}")
    choice = input("Enter choice number: ").strip()
    if choice == "1":
        chosen_domain = "ALL"
    else:
        try:
            idx = int(choice) - 2
            chosen_domain = template_domains[idx]
        except:
            print("Invalid choice. Using ALL.")
            chosen_domain = "ALL"

    val = []
    invalid = []

    print(f"=== Generating: {target} questions | Domain: {chosen_domain} ===")

    while len(val) < target:
        # pick domain
        if chosen_domain == "ALL":
            dom = random.choice(template_domains)
        else:
            dom = chosen_domain

        # generate
        gen = generate_problem(dom, rules)

        # difficulty classification (before solvers)
        diff = classify_difficulty(gen)
        gen["difficulty"] = diff.get("difficulty", "medium")
        gen["difficulty_reason"] = diff.get("reason", "unknown")

        # if generator produced explicit failure marker, skip running solvers
        if gen.get("story_text") == "GENERATOR_FAILED_TO_PRODUCE_PROPER_OUTPUT":
            print("x INVALID: generator failed to produce valid output.")
            invalid.append({"question": gen, "validation": {"final_validation": "invalid", "reason": "generator_failed"}})
            # still log to master
            with open(ALL_Q_PATH, "a") as f:
                f.write(json.dumps({"question": gen, "difficulty": gen["difficulty"]}) + "\n")
            continue

        # run solvers
        A = solve_a(gen)
        B = solve_b(gen)

        # validate
        validation = validate_answers(gen, A, B)

        # master log (always append)
        with open(ALL_Q_PATH, "a") as f:
            f.write(json.dumps({
                "question": gen,
                "difficulty": gen["difficulty"],
                "solver_a": A,
                "solver_b": B,
                "validation": validation
            }) + "\n")

        if validation.get("final_validation") == "valid":
            val.append(gen)
            print("✓ VALID:", gen["id"])
        else:
            print("x INVALID:", validation.get("reasoning", validation))
            invalid.append({
                "question": gen,
                "difficulty": gen["difficulty"],
                "solver_a": A,
                "solver_b": B,
                "validation": validation
            })

    # save outputs
    validated_path = os.path.join(DATA, "validated_questions.json")
    json.dump(val, open(validated_path, "w"), indent=2)
    invalid_path = os.path.join(DATA, "invalid_questions.json")
    json.dump(invalid, open(invalid_path, "w"), indent=2)

    print(f"\n✔ Finished")
    print(f"   - Valid questions saved to:   {validated_path}")
    print(f"   - Invalid questions saved to: {invalid_path}")
    print(f"   - All questions appended to:  {ALL_Q_PATH}")

if __name__ == "__main__":
    run()
