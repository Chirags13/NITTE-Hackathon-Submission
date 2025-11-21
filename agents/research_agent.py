import json, os
# This Research Agent writes a prefilled design_rules.json based on the HydraHacks brief.
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'design_rules.json')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
design_rules = {
    "valid_templates": [
        {
            "domain": "TSD",
            "template": "Two objects at distance D, speeds v1 and v2, meet in t hours -> equation v1*t + v2*t = D",
            "variables": [
                "D",
                "v1",
                "v2"
            ]
        },
        {
            "domain": "Work",
            "template": "Worker A does job in a days, B in b days. Combined work etc.",
            "variables": [
                "a",
                "b"
            ]
        },
        {
            "domain": "Pipes",
            "template": "Pipe A fills in a hours, Pipe B fills in b hours, with leak c hours",
            "variables": [
                "a",
                "b",
                "c"
            ]
        },
        {
            "domain": "Profit",
            "template": "Cost price CP, profit p%, discount d%",
            "variables": [
                "CP",
                "p",
                "d"
            ]
        },
        {
            "domain": "Mixture",
            "template": "Mix x liters and y liters, replace r liters, concentration changes",
            "variables": [
                "V",
                "r"
            ]
        },
        {
            "domain": "Age",
            "template": "Age ratios present and past/future",
            "variables": [
                "ageA",
                "ageB"
            ]
        }
    ],
    "formula_sets": {
        "TSD": "distance = speed * time; relative speed when moving towards = v1+v2",
        "Work": "work rate = 1/time; combined rate = sum rates",
        "Pipes": "fill rates add; leak is negative rate",
        "Profit": "SP = CP*(1+p/100); discount applied on MP",
        "Mixture": "replacement formula for milk-water repeated replacement",
        "Age": "ratios translate to linear equations across years"
    },
    "impossible_checks": [
        "no negative times or distances",
        "speeds should be in realistic ranges (0.1 - 500 km/h)",
        "no zero-division (time or rates must not be zero)",
        "percentages 0-100 unless specified otherwise"
    ],
    "MCQ_distractor_rules": [
        "include common mistakes: swapped speeds, arithmetic error, rounding variant, unit confusion"
    ]
}
with open(OUT, 'w') as f:
    json.dump(design_rules, f, indent=4)
print('Wrote design rules to', OUT)
