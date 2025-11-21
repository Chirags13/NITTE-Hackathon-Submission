import json
import streamlit as st
from pathlib import Path
import pandas as pd
import subprocess

DATA_PATH = Path("data/validated_questions.json")

st.set_page_config(page_title="Quant Generator Dashboard", layout="wide")
st.title("Quant Word Problem Generator — Dashboard")


# -------------------------------
# Load Questions
# -------------------------------

def load_questions():
    if DATA_PATH.exists():
        return json.load(open(DATA_PATH))
    return []


questions = load_questions()

st.sidebar.header("Controls")
generate_count = st.sidebar.number_input("Generate more questions", 1, 50, 5)

if st.sidebar.button("Run Generator"):
    with st.spinner("Generating more questions..."):
        # Run orchestrator as module
        subprocess.run(["python", "-m", "agents.orchestrator", "--target", str(generate_count)])
    st.success("Generation completed!")
    st.rerun()


st.markdown("### Validated Questions")
st.write(f"Total Validated: **{len(questions)}**")

# --------------------------------
# Table summary view
# --------------------------------

if len(questions) > 0:
    df = pd.DataFrame([
        {
            "ID": q.get("id"),
            "Domain": q.get("domain"),
            "Story": q.get("story_text")[:80] + "..." if len(q.get("story_text", "")) > 80 else q.get("story_text"),
        }
        for q in questions
    ])

    st.dataframe(df, height=300, width="stretch")

    # Detailed view
    st.markdown("---")
    st.markdown("### 🔍 View Full Question")

    ids = [q["id"] for q in questions]
    selected_id = st.selectbox("Select a question", ids)

    q = next(item for item in questions if item["id"] == selected_id)

    st.subheader(q["id"])
    st.write("**Domain:**", q["domain"])
    st.write("**Problem:**")
    st.info(q["story_text"])

    st.write("### Options")
    options = q.get("options", {})

    # If list → convert to dict
    if isinstance(options, list):
        options = {k:v for k,v in zip(["A","B","C","D"], options)}

    for key, value in options.items():
        if q.get("correct_option") == key:
            st.success(f"{key}. {value}")
        else:
            st.write(f"{key}. {value}")

    st.write("### Canonical Solution")
    st.code(q.get("canonical_solution", "No solution provided"))

else:
    st.warning("No validated questions found yet. Run generator from the sidebar!")
