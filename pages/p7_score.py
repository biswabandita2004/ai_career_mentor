import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, nav_button, call_claude, parse_json_response, score_bar, tag_html
import plotly.graph_objects as go


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("⭐", "Resume Score",
                   "AI evaluation of your resume quality, ATS compatibility, and overall effectiveness.")

    if not st.session_state.score:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    s = st.session_state.score
    overall = s.get("overall", 78)
    ats     = s.get("ats", 82)
    clarity = s.get("clarity", 74)
    impact  = s.get("impact", 76)
    avg     = round((overall + ats + clarity + impact) / 4)

    # Big score display
    color = "#22c55e" if avg >= 80 else "#f59e0b" if avg >= 65 else "#ef4444"
    st.markdown(f"""
    <div style="text-align:center;padding:24px 0 16px;">
        <div style="font-size:72px;font-weight:800;color:{color};line-height:1">{avg}</div>
        <div style="font-size:14px;color:#64748b;margin-top:4px">Overall Resume Score</div>
        <div style="margin-top:12px">
            {'⭐' * (avg // 20)}{'☆' * (5 - avg // 20)}
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Score bars
    col1, col2 = st.columns(2)
    with col1:
        score_bar("Overall Quality",    overall, "#2563eb")
        score_bar("ATS Compatibility",  ats,     "#7c3aed")
    with col2:
        score_bar("Clarity & Format",   clarity, "#059669")
        score_bar("Impact & Results",   impact,  "#d97706")

    # Radar
    st.markdown("---")
    categories = ["Overall", "ATS", "Clarity", "Impact"]
    values     = [overall, ats, clarity, impact]
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        line_color="#38bdf8",
        fillcolor="rgba(56,189,248,0.12)",
        marker=dict(color="#38bdf8", size=8)
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100],
                            tickvals=[20, 40, 60, 80, 100],
                            tickfont_color="#64748b", gridcolor="#334155", linecolor="#334155"),
            angularaxis=dict(tickfont=dict(color="#e2e8f0", size=13), gridcolor="#1e293b")
        ),
        paper_bgcolor="rgba(0,0,0,0)", height=340,
        margin=dict(t=20, b=20, l=40, r=40), font_color="#e2e8f0", showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

    # Strengths & Improvements
    col_s, col_i = st.columns(2)
    with col_s:
        st.markdown("**✅ Strengths**")
        strengths = s.get("strengths", [])
        for item in strengths:
            st.markdown(f"""
            <div style="background:#14532d22;border:1px solid #14532d44;border-radius:8px;
                        padding:8px 12px;margin-bottom:6px;color:#4ade80;font-size:13px">
                ✓ {item}
            </div>""", unsafe_allow_html=True)

    with col_i:
        st.markdown("**🔧 Improvements**")
        improvements = s.get("improvements", [])
        for item in improvements:
            st.markdown(f"""
            <div style="background:#7f1d1d22;border:1px solid #7f1d1d44;border-radius:8px;
                        padding:8px 12px;margin-bottom:6px;color:#f87171;font-size:13px">
                → {item}
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    summary = s.get("summary", "")
    if summary:
        st.info(f"📋 **AI Assessment:** {summary}")

    # Regenerate with suggestions
    if st.button("🔄 Re-analyze with detailed suggestions"):
        with st.spinner("Re-scoring resume..."):
            try:
                raw = call_claude(
                    f"Score this resume in detail. Return JSON:\n"
                    f"{{\"overall\":N,\"ats\":N,\"clarity\":N,\"impact\":N,"
                    f"\"strengths\":[\"...\",\"...\",\"...\"],"
                    f"\"improvements\":[\"...\",\"...\",\"...\"],"
                    f"\"summary\":\"honest 2-3 sentence assessment\"}}\n\n"
                    f"Resume:\n{st.session_state.resume_text[:1000]}",
                    system="Return only valid JSON. No markdown fences."
                )
                st.session_state.score = parse_json_response(raw)
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")
    st.session_state.completed_steps.add("Resume Score")
    nav_button("View Salary Estimate", "💰 Salary Estimate")
