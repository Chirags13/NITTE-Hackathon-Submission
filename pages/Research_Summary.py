import streamlit as st
import json
from pathlib import Path

st.set_page_config(page_title="Design Rules Viewer", layout="wide")

st.title("Research Agent — Generated Design Rules")

RULES_PATH = Path("data/design_rules.json")

# --------------------
# Load the file
# --------------------
if not RULES_PATH.exists():
    st.error("❌ No design_rules.json found. Run the Research Agent or generate questions first.")
    st.stop()

rules = json.load(open(RULES_PATH, "r"))

# --------------------
# Top Summary
# --------------------
st.markdown("### Summary")
st.write(f"**Total Templates:** {len(rules.get('templates', {}))}")
st.write(f"**Metadata Keys:** {', '.join(rules.keys())}")

st.markdown("---")

# --------------------
# JSON Viewer
# --------------------
st.markdown("### Full Design Rules (JSON Format)")
st.json(rules)

# --------------------
# Pretty Highlighted Viewer (Optional)
# --------------------
st.markdown("### Styled JSON (Better Readability)")

styled = json.dumps(rules, indent=2)

st.markdown(
    f"""
    <div style="
        background:#ffffff;
        padding:20px;
        border-radius:10px;
        border:1px solid #e5e7eb;
        font-size:15px;
        line-height:1.5;
        font-family: 'Consolas', monospace;
        white-space:pre-wrap;
        color:#1e293b;
        ">
        {styled}
    </div>
    """,
    unsafe_allow_html=True
)

# --------------------
# Download Button
# --------------------
st.download_button(
    label="📥 Download design_rules.json",
    data=json.dumps(rules, indent=2),
    file_name="design_rules.json",
    mime="application/json"
)
