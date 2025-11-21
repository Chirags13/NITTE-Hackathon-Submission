import streamlit as st
import json
from pathlib import Path
from accuracy_report import compute_accuracy

VALID_FILE = Path("data/validated_questions.json")

st.set_page_config(page_title="Detailed Report", layout="wide")
st.title("📊 Detailed Question-Level Report")

# ---------------------------------------------------------
# STYLE FIXES (spacing + canonical formatting)
# ---------------------------------------------------------
st.markdown("""
<style>
/* Remove excess padding above/below all expanders */
.stExpander {
    margin-top: 6px !important;
    margin-bottom: 6px !important;
}

/* Remove whitespace inside expanders */
.stExpander > div {
    padding-top: 0px !important;
}

/* Remove padding above canonical block */
.canonical-box {
    margin-top: -10px !important;
}

/* Difficulty badge */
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



# ---------------------------------------------------------
# LOAD + VALIDATION
# ---------------------------------------------------------
if not VALID_FILE.exists():
    st.warning("No validated questions found. Generate some first.")
    st.stop()

raw = json.load(open(VALID_FILE))

ids = [q["question"]["id"] for q in raw]
selected = st.selectbox("Select Question", ids)

entry = next(q for q in raw if q["question"]["id"] == selected)
q = entry["question"]

difficulty = q.get("difficulty", "Unknown").title()


# ---------------------------------------------------------
# TITLE + DIFFICULTY BADGE
# ---------------------------------------------------------
st.markdown(
    f"""
    <div style="
        padding:10px 16px;
        background:#1f1f1f;
        border-radius:8px;
        border-left:4px solid #4a76ff;
        margin-bottom:12px;
        color:#dcdcdc;
    ">
        <h3 style="margin:0;">Question ID: {q['id']}</h3>
        <div class="diff-badge">Difficulty: {difficulty}</div>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# QUESTION + ANSWERS
# ---------------------------------------------------------
st.info(q["story_text"])

st.write("### Options")
for key, value in q["options"].items():
    st.write(f"**{key}.** {value}")

st.write("### Correct Answer")
st.success(q["correct_option"])


# ---------------------------------------------------------
# CANONICAL SOLUTION
# ---------------------------------------------------------
st.write("### Canonical Solution")

solution_text = q.get("canonical_solution", "No solution available.")

st.markdown(
    f"""
    <div class="canonical-box" style="
        background-color:#222;
        padding:16px;
        border-radius:10px;
        color:#e2e2e2;
        font-size:16px;
        white-space:pre-wrap;
        line-height:1.55;
        border:1px solid #3a3a3a;
    ">
        {solution_text}
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------------
# SOLVER DETAILS
# ---------------------------------------------------------
with st.expander("🔧 Solver A Output"):
    st.json(entry.get("solver_a", {}))

with st.expander("🔧 Solver B Output"):
    st.json(entry.get("solver_b", {}))

with st.expander("🔍 Validation Details"):
    st.json(entry.get("validation", {}))


# ---------------------------------------------------------
# DOWNLOAD
# ---------------------------------------------------------
st.download_button(
    label="📥 Download Full JSON Report",
    data=json.dumps(raw, indent=2),
    file_name="full_report.json",
    mime="application/json"
)
