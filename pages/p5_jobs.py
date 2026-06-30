import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, nav_button, call_claude
import plotly.graph_objects as go
import re


JOB_ICONS = {
    "ml": "🤖", "data scientist": "📊", "data engineer": "⚙️",
    "nlp": "💬", "research": "🔬", "software": "💻",
    "ai": "🧠", "computer vision": "👁️", "analyst": "📈",
}


def get_job_icon(title: str) -> str:
    t = title.lower()
    for k, v in JOB_ICONS.items():
        if k in t:
            return v
    return "💼"


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("💼", "Job Recommendations",
                   "Roles matched to your current skill profile with fit scores.")

    if not st.session_state.jobs:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    role = st.session_state.target_role or "AI/ML Engineer"

    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown(f"**Based on your skills for:** {role}")
    with col2:
        if st.button("🔄 Refresh"):
            with st.spinner("Matching jobs..."):
                st.session_state.jobs = call_claude(
                    f"Resume:\n{st.session_state.resume_text[:800]}\nTarget: {role}\n\n"
                    f"Recommend 6 specific job titles with company type, skills overlap %, fit score, and 1-line rationale.",
                    system="You are a job matching expert."
                )
            st.rerun()

    st.markdown("---")

    jobs_text = st.session_state.jobs
    lines = [l.strip() for l in jobs_text.split("\n") if l.strip()]
    blocks = []
    current = []
    for line in lines:
        if re.match(r"^\d+[\.\)]\s", line):
            if current:
                blocks.append(" ".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append(" ".join(current))

    fit_scores = []
    job_titles = []

    if blocks and len(blocks) >= 2:
        cols = st.columns(2)
        for i, block in enumerate(blocks):
            # Extract fit score
            score_match = re.search(r"(\d{2,3})\s*%", block)
            score = int(score_match.group(1)) if score_match else max(60, 90 - i * 5)
            score = min(score, 99)

            title_match = re.match(r"^\d+[\.\)]\s+(.+?)(?:\s[-–:—]|$)", block)
            title = title_match.group(1).rstrip(":-") if title_match else f"Role {i+1}"
            title = title[:45]
            body = re.sub(r"^\d+[\.\)]\s+", "", block)

            fit_scores.append(score)
            job_titles.append(title[:30])
            icon = get_job_icon(title)
            bar_color = "#22c55e" if score >= 80 else "#f59e0b" if score >= 65 else "#ef4444"

            with cols[i % 2]:
                st.markdown(f"""
                <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                            padding:14px 16px;margin-bottom:10px;height:auto;">
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
                        <span style="font-size:20px">{icon}</span>
                        <span style="font-weight:600;color:#e2e8f0;font-size:14px;flex:1">{title}</span>
                        <span style="font-size:18px;font-weight:700;color:{bar_color}">{score}%</span>
                    </div>
                    <div style="height:6px;background:#1e293b;border-radius:3px;overflow:hidden;margin-bottom:10px;border:1px solid #334155">
                        <div style="height:100%;width:{score}%;background:{bar_color};border-radius:3px"></div>
                    </div>
                    <div style="color:#94a3b8;font-size:12px;line-height:1.6">{body[:220]}</div>
                </div>""", unsafe_allow_html=True)
    else:
        st.markdown(jobs_text)

    # Fit score comparison chart
    if fit_scores:
        st.markdown("---")
        st.markdown("**Fit score comparison**")
        colors = ["#22c55e" if s >= 80 else "#f59e0b" if s >= 65 else "#ef4444" for s in fit_scores]
        fig = go.Figure(go.Bar(
            x=job_titles, y=fit_scores,
            marker_color=colors,
            text=[f"{s}%" for s in fit_scores], textposition="outside",
            textfont=dict(color="#e2e8f0", size=12)
        ))
        fig.add_hline(y=75, line_dash="dot", line_color="#64748b",
                      annotation_text="75% threshold", annotation_font_color="#64748b")
        fig.update_layout(
            yaxis=dict(range=[0, 105], color="#94a3b8", gridcolor="#1e293b", title="Fit %"),
            xaxis=dict(color="#e2e8f0", tickangle=-20),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            height=300, margin=dict(t=30, b=60, l=40, r=20),
            font_color="#e2e8f0"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Job search platforms
    st.markdown("---")
    st.markdown("**Where to apply**")
    platforms = [
        ("LinkedIn", "linkedin.com/jobs", "#0077b5"),
        ("Naukri", "naukri.com", "#ff7555"),
        ("AngelList", "wellfound.com", "#000000"),
        ("Internshala", "internshala.com", "#00a651"),
        ("Indeed", "indeed.co.in", "#003a9b"),
    ]
    p_cols = st.columns(len(platforms))
    for col, (name, url, color) in zip(p_cols, platforms):
        col.markdown(f"""
        <div style="text-align:center;background:#1e293b;border:1px solid #334155;
                    border-radius:8px;padding:10px 6px;">
            <div style="color:{color};font-weight:600;font-size:13px">{name}</div>
            <div style="color:#64748b;font-size:10px;margin-top:2px">{url}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.session_state.completed_steps.add("Job Matches")
    nav_button("Practice Interviews", "🎤 Interview Prep")
