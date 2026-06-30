import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, tag_html, nav_button
import plotly.graph_objects as go


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("⚠️", "Skill Gaps",
                   "High-demand skills for your target role that aren't yet in your resume.")

    if not st.session_state.missing_skills:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    missing = st.session_state.missing_skills
    role = st.session_state.target_role or "AI/ML Engineer"

    col1, col2, col3 = st.columns(3)
    col1.metric("Current Skills", len(st.session_state.skills))
    col2.metric("Missing Skills", len(missing))
    score = round(len(st.session_state.skills) / (len(st.session_state.skills) + len(missing)) * 100)
    col3.metric("Readiness Score", f"{score}%")

    st.markdown("---")

    # Gap bar chart
    importance = [95, 90, 85, 82, 78, 75, 72, 70, 68, 65, 62, 60]
    items = missing[:len(importance)]
    imp = importance[:len(items)]

    fig = go.Figure(go.Bar(
        x=imp, y=items, orientation="h",
        marker=dict(
            color=imp,
            colorscale=[[0, "#1e3a5f"], [0.5, "#2563eb"], [1, "#38bdf8"]],
            showscale=False
        ),
        text=[f"{v}%" for v in imp], textposition="auto",
        textfont=dict(color="#e2e8f0", size=12)
    ))
    fig.update_layout(
        xaxis=dict(title="Market Demand %", color="#94a3b8", gridcolor="#1e293b", range=[50, 100]),
        yaxis=dict(color="#e2e8f0", tickfont_size=13),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=max(280, len(items) * 36 + 60),
        margin=dict(t=10, b=40, l=10, r=20), font_color="#e2e8f0"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Missing skills**")
    st.markdown(tag_html(missing, "red"), unsafe_allow_html=True)

    st.markdown("---")
    # Priority buckets
    st.markdown("**Priority levels**")
    c1, c2, c3 = st.columns(3)
    n = len(missing)
    with c1:
        st.markdown("🔴 **Learn first**")
        for s in missing[:max(1, n // 3)]:
            st.markdown(f"- {s}")
    with c2:
        st.markdown("🟡 **Learn next**")
        for s in missing[max(1, n//3):max(2, 2*n//3)]:
            st.markdown(f"- {s}")
    with c3:
        st.markdown("🟢 **Nice to have**")
        for s in missing[max(2, 2*n//3):]:
            st.markdown(f"- {s}")

    st.markdown("---")
    st.session_state.completed_steps.add("Skill Gaps")
    nav_button("Get Course Recommendations", "📚 Course Recs")
