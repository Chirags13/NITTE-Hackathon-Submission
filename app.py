import json
import time
import streamlit as st
from pathlib import Path
import pandas as pd
import subprocess
from accuracy_report import compute_accuracy

# ===========================
# LIGHT NEO-BRUTALIST THEME
# ===========================
st.set_page_config(
    page_title="Quant Generator Dashboard",
    layout="wide"
)
st.markdown("""
<style>

/* ---- Change ALL expander dropdown arrows ---- */

details summary p {
    font-size: 18px !important;
}

/* Remove default arrow */
details summary::-webkit-details-marker {
    display: none;
}

/* Add custom arrow */
details summary::before {
    content: "▼ ";              /* Closed state icon */
    color: #ff8c00;             /* Orange */
    font-size: 18px;
    font-weight: 700;
    margin-right: 5px;
}

details[open] summary::before {
    content: "▲ ";              /* Open state icon */
    color: #00eaff;             /* Cyan */
}

</style>
""", unsafe_allow_html=True)

# CUSTOM CSS
st.markdown("""
<style>
/* ---- Change ALL expander dropdown arrows ---- */

details summary p {
    font-size: 18px !important;
}

/* Remove default arrow */
details summary::-webkit-details-marker {
    display: none;
}

/* Add custom arrow */
details summary::before {
    content: "▼ ";              /* Closed state icon */
    color: #ff8c00;             /* Orange */
    font-size: 18px;
    font-weight: 700;
    margin-right: 5px;
}

details[open] summary::before {
    content: "▲ ";              /* Open state icon */
    color: #00eaff;             /* Cyan */
}
/* HEADERS */
h1, h2, h3 {
    font-weight: 800 !important;
    letter-spacing: -1px;
}

/* MAIN TITLE */
.big-title {
    font-size: 40px;
    font-weight: 900;
    padding: 10px 0px;
    background: linear-gradient(90deg, #ff7f50, #ffce00);
    -webkit-background-clip: text;
    color: transparent;
}

/* BUTTONS */
.stButton>button {
    background-color: #FF7F50;
    border: 3px solid black;
    padding: 6px 16px;
    font-weight: 700;
    border-radius: 6px;
}
.stButton>button:hover {
    background-color: #FF6F3C;
    border-color: #000;
}

/* CONTAINERS */
.block {
    padding: 18px;
    border: 3px solid black;
    border-radius: 8px;
    background: #ffffff;
    margin-bottom: 14px;
}

/* PROGRESS BAR LABEL */
.progress-text {
    font-weight: 700;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

#sidebar-toggle {
    position: fixed;
    left: 12px;
    top: 12px;
    z-index: 9999;
    background: #3B82F6;
    color: white;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
}

.sidebar-collapsed [data-testid="stSidebar"] {
    width: 0 !important;
    min-width: 0 !important;
    overflow: hidden !important;
}

</style>

<script>
function toggleSidebar() {
    const body = window.parent.document.body;
    body.classList.toggle('sidebar-collapsed');
}
</script>

<div id="sidebar-toggle" onclick="toggleSidebar()">☰</div>

""", unsafe_allow_html=True)

# =============================================
# LOAD VALIDATED QUESTIONS
# =============================================
VALID_FILE = Path("data/validated_questions.json")

def load_questions():
    if not VALID_FILE.exists():
        return []
    raw = json.load(open(VALID_FILE, "r"))
    formatted = []
    for entry in raw:
        if "question" in entry:
            q = entry["question"]
            q["solver_a"] = entry.get("solver_a", {})
            q["solver_b"] = entry.get("solver_b", {})
            q["validation"] = entry.get("validation", {})
            formatted.append(q)
    return formatted

questions = load_questions()

# =============================================
# MAIN HEADING
# =============================================
st.markdown('<div class="big-title">SELF-VALIDATING QUANT WORD PROBLEM GENERATOR & DEPLOYER</div>', unsafe_allow_html=True)

st.write("---")

# =============================================
# GENERATION CONTROLS (INLINE)
# =============================================
col1, col2 = st.columns([1, 1])

with col1:
    target = st.number_input("Number of Questions", 1, 50, 5)

with col2:
    domain = st.selectbox("Domain", [
        "ALL",
        "Time, Speed & Distance",
        "Work & Time",
        "Pipes & Cisterns",
        "Profit, Loss & Discount",
        "Mixtures & Ratio",
        "Age-Based Problems"
    ])

run_button = st.button("⚙️ Run Generator", use_container_width=True)

# =============================================
# RUN GENERATOR
# =============================================
if run_button:
    st.markdown("<div class='progress-text'>Running Agents… Please wait</div>", unsafe_allow_html=True)
    progress = st.progress(0)

    for i in range(1, 101, 15):
        progress.progress(i)
        time.sleep(0.15)

    subprocess.run([
        "python", "-m", "agents.orchestrator",
        "--target", str(target),
        "--domain", domain
    ])

    st.success("Generation complete!")
    st.rerun()

# =============================================
# NAVIGATION BUTTONS
# =============================================
colA, colB, colC = st.columns(3)

with colA:
    st.page_link("pages/Research_Summary.py", label="View Research Summary", icon="📐")

with colB:
    st.page_link("pages/Quiz.py", label="Start Quiz", icon="📘")

with colC:
    st.page_link("pages/Report.py", label="View Detailed Report", icon="📊")


st.write("---")

# =============================================
# ACCURACY REPORT SECTION
# =============================================
st.header("📊 Accuracy Report") 

summary = compute_accuracy()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Generated", summary["valid_questions"] + summary["invalid_questions"])
col2.metric("Valid", summary["valid_questions"])
col3.metric("Invalid", summary["invalid_questions"])
col4.metric("Acceptance Rate", f"{(summary['valid_questions'] / (summary['valid_questions'] + summary['invalid_questions'])) * 100:.2f}%")

# Domain Accuracy display
st.subheader("Domain Accuracy")
for dom, info in summary["domain_accuracy"].items():
    st.write(f"**{dom}**: {info['valid']} / {info['total']} valid")

# Difficulty distribution
with st.expander("Difficulty Distribution (Valid Only)"):
    st.json(summary["difficulty_distribution"])

# Solver agreement
with st.expander("Solver Agreement"):
    st.json(summary["solver_agreement"])

st.write("---")
st.info("Use the sidebar options to generate fresh batches and navigate to quiz or detailed view.")
