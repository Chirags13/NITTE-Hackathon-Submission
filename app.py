import json
import streamlit as st
from pathlib import Path
import pandas as pd
import subprocess

# ================================
# FILE PATHS
# ================================
VALID_FILE = Path("data/validated_questions.json")

st.set_page_config(page_title="Quant Generator Dashboard", layout="wide")
st.title("Quant Word Problem Generator — Dashboard")


# ================================
# LOAD QUESTIONS SAFELY
# ================================
def load_questions():
    if not VALID_FILE.exists():
        return []

    raw = json.load(open(VALID_FILE, "r"))
    cleaned = []

    for entry in raw:
        # Your file format: [{"question": {...}, "solver_a": {...}, ...}]
        if "question" in entry:
            q = entry["question"]

            # merge solver + validation for UI access
            q["solver_a"] = entry.get("solver_a", {})
            q["solver_b"] = entry.get("solver_b", {})
            q["validation"] = entry.get("validation", {})

            cleaned.append(q)

        # fallback safety (old format)
        elif isinstance(entry, dict):
            cleaned.append(entry)

    return cleaned


questions = load_questions()

# ================================
# SIDEBAR CONTROLS
# ================================
st.sidebar.header("Controls")
st.sidebar.subheader("Generation Settings")

generate_count = st.sidebar.number_input("How many questions?", 1, 50, 5)

domain_choices = [
    "ALL",
    "Time, Speed & Distance",
    "Work & Time",
    "Pipes & Cisterns",
    "Profit, Loss & Discount",
    "Mixtures & Ratio",
    "Age-Based Problems"
]

selected_domain = st.sidebar.selectbox("Select domain", domain_choices)

if st.sidebar.button("Run Generator"):
    with st.spinner("Generating more questions..."):
        subprocess.run([
            "python", "-m", "agents.orchestrator",
            "--target", str(generate_count),
            "--domain", selected_domain
        ])
    st.success("Generation completed!")
    st.rerun()

# ================================
# MAIN TABLE - VALIDATED QUESTIONS
# ================================
st.markdown("### Validated Questions")
st.write(f"Total Validated: **{len(questions)}**")

if len(questions) == 0:
    st.warning("No validated questions found yet. Run generator from the sidebar!")
    st.stop()

# TABLE VIEW
df = pd.DataFrame([
    {
        "ID": q.get("id"),
        "Domain": q.get("domain"),
        "Story": q.get("story_text", "")[:80] + "..." if len(q.get("story_text", "")) > 80 else q.get("story_text")
    }
    for q in questions
])

st.dataframe(df, height=300, width="stretch")

# ================================
# DETAIL VIEW OF SELECTED QUESTION
# ================================
st.markdown("---")
st.markdown("### 🔍 View Full Question")

# Build ID list for dropdown
ids = [q.get("id") for q  in questions if q.get("id")]
selected_id = st.selectbox("Select a question", ids)

def find_question(qid):
    for q in questions:
        if q.get("id") == qid:
            return q
    return None

q = find_question(selected_id)

if q is None:
    st.error("❌ Could not load this question due to inconsistent format.")
    st.stop()

# ================================
# DISPLAY QUESTION DETAILS
# ================================
st.subheader(q.get("id"))
st.write("**Domain:**", q .get("domain", "Unknown"))
st.write("**Problem:**")
st.info(q.get("story_text", "No story text available"))

# OPTIONS
st.write("### Options")
options = q.get("options", {})

# list → A,B,C,D dict
if isinstance(options, list):
    options = {k: v for k, v in zip(["A", "B", "C", "D"], options)}

correct = q.get("correct_option")

for key, value in options.items():
    if key == correct:
        st.success(f"{key}. {value}")
    else:
        st.write(f"{key}. {value}")

# SOLUTION
st.write("### Canonical Solution")
st.code(q.get("canonical_solution", "No solution provided"))

# OPTIONAL: Solver and validation if you want below
with st.expander("🔧 Solver A Output"):
    st.json(q.get("solver_a", {}))

with st.expander("🔧 Solver B Output"):
    st.json(q.get("solver_b", {}))

with st.expander("🔍 Validation Details"):
    st.json(q.get("validation", {}))
