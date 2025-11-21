import json
import os

DATA_DIR = "data"

FILE_ALL = os.path.join(DATA_DIR, "all_generated_questions.jsonl")
FILE_VALID = os.path.join(DATA_DIR, "validated_questions.json")
FILE_INVALID = os.path.join(DATA_DIR, "invalid_questions.json")
FILE_OUT = os.path.join(DATA_DIR, "accuracy_report_summary.json")


def load_jsonl(path):
    items = []
    if not os.path.exists(path):
        return items

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)

                # --- FIX 1: unwrap lists ---
                if isinstance(obj, list):
                    for element in obj:
                        if isinstance(element, dict):
                            items.append(element)
                    continue

                # --- FIX 2: skip non-dicts ---
                if not isinstance(obj, dict):
                    continue

                items.append(obj)
            except:
                continue
    return items


def load_json(path):
    if not os.path.exists(path):
        return []
    try:
        data = json.load(open(path, "r", encoding="utf-8"))

        # --- FIX 3: unwrap if file contains a list of lists ---
        if isinstance(data, list):
            flat = []
            for x in data:
                if isinstance(x, list):
                    flat.extend(filter(lambda y: isinstance(y, dict), x))
                elif isinstance(x, dict):
                    flat.append(x)
            return flat

        return data if isinstance(data, list) else []

    except:
        return []


def compute_accuracy():
    all_q = load_jsonl(FILE_ALL)
    valid_q = load_json(FILE_VALID)
    invalid_q = load_json(FILE_INVALID)

    total = len(all_q)
    valid = len(valid_q)
    invalid = len(invalid_q)

    # regenerations = (total - valid - invalid) but currently 1:1
    regenerations = 0

    acceptance_rate = round((valid / total) * 100, 2) if total else 0

    # domain-wise accuracy
    domain_stats = {}
    for entry in valid_q:
        q = entry.get("question", entry)  # fallback
        domain = q.get("domain", "Unknown")

        if domain not in domain_stats:
            domain_stats[domain] = {"valid": 0, "total": 0}

        domain_stats[domain]["valid"] += 1

    for entry in all_q:
        q = entry.get("question", entry)
        domain = q.get("domain", "Unknown")
        if domain not in domain_stats:
            domain_stats[domain] = {"valid": 0, "total": 0}
        domain_stats[domain]["total"] += 1

    # difficulty distribution (valid only)
    difficulty_dist = {"easy": 0, "medium": 0, "hard": 0}
    for entry in valid_q:
        diff = entry.get("difficulty", "").lower()
        if diff in difficulty_dist:
            difficulty_dist[diff] += 1

    # solver agreement
    matches = 0
    mismatches = 0
    for entry in valid_q:
        v = entry.get("validation", {})
        if v.get("match_A") and v.get("match_B"):
            matches += 1
        else:
            mismatches += 1

    summary = {
        "total_generated": total,
        "valid_questions": valid,
        "invalid_questions": invalid,
        "regenerations": regenerations,
        "acceptance_rate_percent": acceptance_rate,
        "domain_accuracy": domain_stats,
        "difficulty_distribution": difficulty_dist,
        "solver_agreement": {
            "matches": matches,
            "mismatches": mismatches
        }
    }

    json.dump(summary, open(FILE_OUT, "w", encoding="utf-8"), indent=2)
    return summary


if __name__ == "__main__":
    summary = compute_accuracy()
    print("\n=== 📊 ACCURACY REPORT ===\n")
    print(f"Total Generated:      {summary['total_generated']}")
    print(f"Valid Questions:      {summary['valid_questions']}")
    print(f"Invalid Questions:    {summary['invalid_questions']}")
    print(f"Regenerations:        {summary['regenerations']}")
    print(f"Acceptance Rate:      {summary['acceptance_rate_percent']}%\n")

    print("=== Domain-wise Accuracy ===")
    for dom, info in summary["domain_accuracy"].items():
        print(f"{dom}: {info['valid']}/{info['total']} valid")

    print("\n=== Difficulty Distribution (Valid Only) ===")
    for level, count in summary["difficulty_distribution"].items():
        print(f"{level.title()}: {count}")

    print("\n=== Solver Agreement ===")
    sa = summary["solver_agreement"]
    print(f"Matches:    {sa['matches']}")
    print(f"Mismatches: {sa['mismatches']}")

    print(f"\nReport saved to: {FILE_OUT}")
    print("\n=============================\n")
