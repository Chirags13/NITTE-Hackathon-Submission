# agents/generator_agent.py
import json, uuid, random
from utils.helpers import llm_call, safe_parse_json
from utils.prompts import GENERATOR_PROMPT_TEMPLATE

# Mapping simplified domain → full domain names
DOMAIN_MAP = {
    "TSD": "Time, Speed & Distance",
    "Work": "Work & Time",
    "Pipes": "Pipes & Cisterns",
    "Profit": "Profit, Loss & Discount",
    "Mixture": "Mixtures & Ratio",
    "Age": "Age-Based Problems"
}


def generate_problem(domain="any", rules=None):
    """
    STRICT MCQ Generator (Template-first, fallback-safe)
    Produces guaranteed JSON that works with validator + solvers.
    """

    # Map simplified domain to full domain name
    if rules and domain in DOMAIN_MAP:
        domain_full = DOMAIN_MAP[domain]
    else:
        domain_full = domain

    # TEMPLATE-BASED GENERATION
    if rules and "templates" in rules and domain_full in rules["templates"]:
        template_list = rules["templates"][domain_full]
        if template_list:
            template = random.choice(template_list)

            # generate variable values
            variables = {}
            for var, spec in template.get("variables", {}).items():
                vtype = spec.get("type", "int")
                if vtype == "text":
                    variables[var] = random.choice(spec.get("values", ["Alice", "Bob"]))
                else:
                    mn = spec.get("min", 1)
                    mx = spec.get("max", 20)
                    if vtype == "int":
                        variables[var] = random.randint(mn, mx)
                    elif vtype == "float":
                        variables[var] = round(random.uniform(mn, mx), 2)
                    elif vtype == "percent":
                        variables[var] = random.randint(mn, mx)
                    else:
                        variables[var] = random.randint(mn, mx)

            # fill story text and enforce simple plausibility
            try:
                story = template["story_template"].format(**variables)
            except Exception:
                story = template["story_template"]

            # basic plausibility fixes (avoid same-from-to nonsense)
            if "from" in story or "to" in story or "travels" in story:
                # if template had two names, ensure they are different
                if "name" in variables and "name2" in variables and variables["name"] == variables["name2"]:
                    variables["name2"] = variables["name"] + "_2"
                    try:
                        story = template["story_template"].format(**variables)
                    except:
                        pass

            # Strict MCQ LLM call
            payload = {
                "id": str(uuid.uuid4())[:8],
                "domain": domain_full,
                "story_text": story,
                "variables": variables,
                "solution_logic": template.get("solution_logic", ""),
                "generation_metadata": {
                    "template_used": template.get("template_id", "unknown"),
                    "variables_used": variables,
                    "method": "template"
                }
            }

            msgs = [
                {
                    "role": "system",
                    "content": (
                        "Return ONLY valid JSON following EXACTLY this schema:\n"
                        "{\n"
                        "  \"id\": \"string\",\n"
                        "  \"domain\": \"string\",\n"
                        "  \"story_text\": \"string\",\n"
                        "  \"options\": {\"A\": \"\", \"B\": \"\", \"C\": \"\", \"D\": \"\"},\n"
                        "  \"correct_option\": \"A|B|C|D\",\n"
                        "  \"canonical_solution\": \"string\",\n"
                        "  \"generation_metadata\": {}\n"
                        "}\nNO markdown. NO explanation. ONLY JSON."
                    )
                },
                {"role": "user", "content": GENERATOR_PROMPT_TEMPLATE},
                {"role": "user", "content": json.dumps(payload)}
            ]

            raw = llm_call(msgs, model="gemini-2.5-flash")
            obj = safe_parse_json(raw)
            return enforce_schema(obj, domain_full)

    # FALLBACK: return a clearly marked failure object (safer than uncontrolled LLM)
    fallback = {
        "id": str(uuid.uuid4())[:8],
        "domain": domain_full,
        "story_text": "GENERATOR_FAILED_TO_PRODUCE_PROPER_OUTPUT",
        "options": {"A": "N/A", "B": "N/A", "C": "N/A", "D": "N/A"},
        "correct_option": "A",
        "canonical_solution": "Generator fallback used.",
        "generation_metadata": {"method": "fallback"}
    }
    return fallback


def enforce_schema(obj, domain):
    """Ensures JSON ALWAYS matches the strict MCQ schema."""
    # If obj is None or malformed, create a default error object
    if not isinstance(obj, dict):
        obj = {}

    REQUIRED = {
        "id": str(uuid.uuid4())[:8],
        "domain": domain,
        "story_text": "MISSING_STORY",
        "options": {"A": "Option A missing", "B": "Option B missing", "C": "Option C missing", "D": "Option D missing"},
        "correct_option": "A",
        "canonical_solution": "Solution missing.",
        "generation_metadata": {"template_used": "unknown", "variables_used": {}, "method": "unknown"}
    }

    for k, v in REQUIRED.items():
        if k not in obj or obj[k] in [None, "", []]:
            obj[k] = v

    # Convert list options -> dict if necessary
    if isinstance(obj.get("options"), list):
        opts = obj["options"]
        if len(opts) == 4:
            obj["options"] = {"A": opts[0], "B": opts[1], "C": opts[2], "D": opts[3]}
        else:
            obj["options"] = REQUIRED["options"]

    # Validate correct_option
    if obj.get("correct_option") not in ["A", "B", "C", "D"]:
        # try to match by value
        corr = obj.get("correct_option")
        if isinstance(corr, str):
            for letter, text in obj["options"].items():
                if corr.strip().lower() == text.strip().lower():
                    obj["correct_option"] = letter
                    break
            else:
                obj["correct_option"] = "A"
        else:
            obj["correct_option"] = "A"

    # ensure canonical_solution string
    if not isinstance(obj.get("canonical_solution"), str) or obj["canonical_solution"] == "":
        obj["canonical_solution"] = "Solution not provided."

    # ensure generation_metadata exists
    if "generation_metadata" not in obj or not isinstance(obj["generation_metadata"], dict):
        obj["generation_metadata"] = REQUIRED["generation_metadata"]

    return obj
