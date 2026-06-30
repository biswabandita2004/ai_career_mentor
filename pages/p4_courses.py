import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, nav_button, call_claude


PLATFORM_ICONS = {
    "coursera": "🎓", "udemy": "📹", "deeplearning": "🧠", "google": "🔵",
    "microsoft": "🪟", "aws": "☁️", "fast.ai": "⚡", "huggingface": "🤗",
    "youtube": "▶️", "kaggle": "📊", "linkedin": "💼",
}


def get_platform_icon(text: str) -> str:
    t = text.lower()
    for k, v in PLATFORM_ICONS.items():
        if k in t:
            return v
    return "📚"


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("📚", "Course Recommendations",
                   "Personalized learning path to close your skill gaps and advance your career.")

    if not st.session_state.courses:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    role = st.session_state.target_role or "AI/ML Engineer"

    # Refresh button
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown(f"**Tailored for:** {role}")
    with col2:
        if st.button("🔄 Refresh", help="Generate new recommendations"):
            with st.spinner("Generating..."):
                st.session_state.courses = call_claude(
                    f"Skills: {', '.join(st.session_state.skills[:10])}\n"
                    f"Missing: {', '.join(st.session_state.missing_skills[:8])}\n"
                    f"Target role: {role}\n\n"
                    f"Recommend 6 specific online courses. For each include: title, platform, duration, skill covered, and a 1-sentence reason. "
                    f"Format as a numbered list.",
                    system="You are a learning path advisor. Be specific, include real course names."
                )
            st.rerun()

    st.markdown("---")

    # Render courses as cards
    courses_text = st.session_state.courses
    lines = [l.strip() for l in courses_text.split("\n") if l.strip()]

    # Try to parse numbered items
    import re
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

    if blocks and len(blocks) >= 3:
        for i, block in enumerate(blocks):
            icon = get_platform_icon(block)
            # Extract title (text before first dash or colon after the number)
            title_match = re.match(r"^\d+[\.\)]\s+(.+?)(?:\s[-–:]\s|$)", block)
            title = title_match.group(1) if title_match else f"Course {i+1}"
            body = re.sub(r"^\d+[\.\)]\s+", "", block)

            with st.container():
                st.markdown(f"""
                <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                            padding:14px 16px;margin-bottom:10px;">
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                        <span style="font-size:20px">{icon}</span>
                        <span style="font-weight:600;color:#e2e8f0;font-size:14px">{title}</span>
                        <span style="margin-left:auto;background:#1e40af22;color:#60a5fa;
                                     border:1px solid #1e40af44;border-radius:12px;
                                     padding:2px 10px;font-size:11px">Course {i+1}</span>
                    </div>
                    <div style="color:#94a3b8;font-size:13px;line-height:1.6">{body}</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown(courses_text)

    # Learning timeline
    st.markdown("---")
    st.markdown("**Estimated learning timeline**")
    milestones = [
        ("Week 1–2",  "Foundation: Core gaps (Docker, MLflow basics)", "#2563eb"),
        ("Week 3–6",  "Intermediate: LangChain, Vector DBs, LLM APIs", "#7c3aed"),
        ("Week 7–10", "Advanced: MLOps pipeline, Kubernetes, CI/CD", "#059669"),
        ("Week 11–12","Portfolio: Build 1–2 projects showcasing new skills", "#d97706"),
    ]
    for period, goal, color in milestones:
        st.markdown(f"""
        <div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:10px;">
            <div style="min-width:90px;background:{color}22;color:{color};border:1px solid {color}44;
                        border-radius:12px;padding:3px 10px;font-size:11px;font-weight:600;text-align:center">
                {period}
            </div>
            <div style="color:#e2e8f0;font-size:13px;padding-top:3px">{goal}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.session_state.completed_steps.add("Course Recs")
    nav_button("See Job Matches", "💼 Job Matches")
