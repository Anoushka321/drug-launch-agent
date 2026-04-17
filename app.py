import streamlit as st
import pandas as pd
import glob
import os
from db import init_db, query_db
from agent import run_agent

st.set_page_config(page_title="Drug Launch Intelligence", layout="wide")
init_db()

st.title("Drug Launch Intelligence Agent")
st.caption("Powered by FDA API, ClinicalTrials.gov, RSS feeds + Claude")

# ── Sidebar: Ask the agent anything ──────────────────────────────────────────
with st.sidebar:
    st.header("Ask the agent")
    question = st.text_area(
        "Your question",
        placeholder="What oncology drugs were approved this month?"
    )
    if st.button("Run agent", type="primary"):
        with st.spinner("Agent thinking..."):
            answer = run_agent(question)
        st.markdown(answer)

# ── Tab layout ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "FDA Approvals", "Clinical Trials", "News Feed", "Weekly Briefs"
])

with tab1:
    st.subheader("Recent FDA approvals")
    rows = query_db("SELECT * FROM fda_approvals ORDER BY approval_date DESC LIMIT 50")
    if rows:
        df = pd.DataFrame(rows)
        search = st.text_input("Filter by drug name or sponsor")
        if search:
            mask = df.apply(lambda r: search.lower() in str(r).lower(), axis=1)
            df = df[mask]
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No FDA data yet. Run `python scheduler.py` first.")

with tab2:
    st.subheader("Clinical trial pipeline")
    rows = query_db("SELECT * FROM clinical_trials ORDER BY fetched_at DESC LIMIT 100")
    if rows:
        df = pd.DataFrame(rows)
        col1, col2 = st.columns(2)
        with col1:
            phases = ["All"] + sorted(df["phase"].dropna().unique().tolist())
            phase_filter = st.selectbox("Phase", phases)
        with col2:
            statuses = ["All"] + sorted(df["status"].dropna().unique().tolist())
            status_filter = st.selectbox("Status", statuses)
        if phase_filter != "All":
            df = df[df["phase"] == phase_filter]
        if status_filter != "All":
            df = df[df["status"] == status_filter]
        st.dataframe(
            df[["nct_id", "title", "phase", "status", "condition", "sponsor", "primary_completion"]],
            use_container_width=True
        )
    else:
        st.info("No trial data yet.")

with tab3:
    st.subheader("Industry news")
    rows = query_db("SELECT * FROM news_items ORDER BY published DESC LIMIT 50")
    if rows:
        for item in rows[:20]:
            with st.expander(item["title"]):
                st.caption(f"{item['source']} — {item['published']}")
                st.write(item["summary"])
                st.markdown(f"[Read full article]({item['url']})")
    else:
        st.info("No news yet.")

with tab4:
    st.subheader("Weekly briefs archive")
    briefs = sorted(glob.glob("briefs/*.md"), reverse=True)
    if briefs:
        selected = st.selectbox("Select brief", briefs)
        with open(selected) as f:
            st.markdown(f.read())
        pdf_path = selected.replace(".md", ".pdf")
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "Download PDF",
                    f,
                    file_name=os.path.basename(pdf_path)
                )
    else:
        st.info("No briefs generated yet. Run `python scheduler.py`.")
