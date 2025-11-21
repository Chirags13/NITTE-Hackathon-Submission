import streamlit as st
import json
from pathlib import Path

VALID_FILE = Path("data/validated_questions.json")

st.set_page_config(page_title="Quiz", layout="wide")

st.title("📘 Take the Quiz")

def load_questions():
    if VALID_FILE.exists():
        raw = json.load(open(VALID_FILE))
        return [e["question"] for e in raw]
    return []

questions = load_questions()

if not questions:
    st.warning("No questions available. Generate them from the main page.")
    st.stop()

score = 0
responses = {}

for q in questions:
    st.write("---")
    st.subheader(q["story_text"])
    options = q.get("options", {})

    answer = st.radio(
        f"Choose an answer (ID: {q['id']})",
        list(options.items()),
        format_func=lambda x: f"{x[0]}. {x[1]}"
    )
    responses[q["id"]] = answer[0]

st.write("---")
if st.button("Submit Quiz"):
    correct = 0
    for q in questions:
        if responses.get(q["id"]) == q["correct_option"]:
            correct += 1

    st.success(f"Your Score: {correct}/{len(questions)}")
