import streamlit as st
import json
from pathlib import Path

VALID_FILE = Path("data/validated_questions.json")

st.set_page_config(page_title="Quiz", layout="wide")

st.title("📘 Take the Quiz")

# ------------------------
# LOAD QUESTIONS
# ------------------------
def load_questions():
    if VALID_FILE.exists():
        raw = json.load(open(VALID_FILE))
        return [e["question"] for e in raw]
    return []

questions = load_questions()

if not questions:
    st.warning("No questions available. Generate them from the main page.")
    st.stop()

# Difficulty badge styling
st.markdown("""
<style>
.diff-badge {
    background-color:#e7f3ff;
    padding:6px 12px;
    border-radius:6px;
    color:#004f91;
    font-weight:600;
    font-size:14px;
    border:1px solid #b7d9ff;
    display:inline-block;
    margin-bottom:12px;
}
</style>
""", unsafe_allow_html=True)

responses = {}

# ------------------------
# RENDER QUESTIONS
# ------------------------
for q in questions:
    st.write("---")
    st.subheader(q["story_text"])

    # Show difficulty
    difficulty = q.get("difficulty", "Unknown").title()
    st.markdown(f"<div class='diff-badge'>Difficulty: {difficulty}</div>", unsafe_allow_html=True)

    options = q.get("options", {})

    answer = st.radio(
        f"Choose an answer (ID: {q['id']})",
        list(options.items()),
        format_func=lambda x: f"{x[0]}. {x[1]}"
    )
    responses[q["id"]] = answer[0]

# ------------------------
# SUBMIT
# ------------------------
st.write("---")
if st.button("Submit Quiz"):
    correct = sum(1 for q in questions if responses.get(q["id"]) == q["correct_option"])
    st.success(f"Your Score: {correct}/{len(questions)}")
