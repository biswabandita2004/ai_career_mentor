import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, nav_button, call_claude


CATEGORIES = {
    "Technical": "⚙️",
    "Project-Based": "🏗️",
    "Behavioral": "🧠",
    "Situational": "🎭",
}


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("🎤", "Interview Prep",
                   "Practice with AI-generated questions tailored to your resume and role.")

    if not st.session_state.questions:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    questions = st.session_state.questions
    role = st.session_state.target_role or "AI/ML Engineer"

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Questions", len(questions))
    col2.metric("Target Role", role)
    col3.metric("Difficulty", "Mixed")

    st.markdown("---")

    # Mode toggle
    mode = st.radio("Mode", ["📖 Study Mode", "✍️ Practice Mode"], horizontal=True)

    if "answered" not in st.session_state:
        st.session_state.answered = {}
    if "feedback" not in st.session_state:
        st.session_state.feedback = {}

    for i, q in enumerate(questions):
        q_key = f"q_{i}"
        fb_key = f"fb_{i}"
        ans_key = f"ans_{i}"

        with st.expander(f"Q{i+1}: {q[:80]}{'...' if len(q)>80 else ''}", expanded=False):
            st.markdown(f"**{q}**")

            if "Practice" in mode:
                ans = st.text_area(
                    "Your answer",
                    key=ans_key,
                    height=120,
                    placeholder="Type your answer here... (use STAR method for behavioral questions)"
                )
                col_a, col_b = st.columns([1, 3])
                with col_a:
                    if st.button("📝 Get AI Feedback", key=f"btn_{i}"):
                        if ans.strip():
                            with st.spinner("Evaluating your answer..."):
                                feedback = call_claude(
                                    f"Interview question: {q}\n"
                                    f"Candidate answer: {ans}\n"
                                    f"Role: {role}\n\n"
                                    f"Evaluate this answer. Give:\n"
                                    f"1. Score out of 10\n"
                                    f"2. What was good (2-3 points)\n"
                                    f"3. What to improve (2-3 points)\n"
                                    f"4. A better sample answer in 3-4 sentences",
                                    system="You are an experienced technical interviewer. Be honest and constructive."
                                )
                            st.session_state.feedback[fb_key] = feedback
                        else:
                            st.warning("Write your answer first!")
                with col_b:
                    if fb_key in st.session_state.feedback:
                        st.success("Feedback ready ↓")

                if fb_key in st.session_state.feedback:
                    st.markdown("---")
                    st.markdown("**🤖 AI Feedback**")
                    st.info(st.session_state.feedback[fb_key])

            else:
                # Study mode: show hints
                if st.button("💡 Show Hint", key=f"hint_{i}"):
                    with st.spinner("Generating hint..."):
                        hint = call_claude(
                            f"Give a brief hint (3-4 sentences) for answering this interview question for a {role} role:\n{q}\n\n"
                            f"Focus on: what to mention, key concepts, structure to use.",
                            system="You are an interview coach. Give concise, actionable hints."
                        )
                    st.info(f"💡 {hint}")

    st.markdown("---")

    # Quick tips
    st.markdown("**Interview tips**")
    tips = [
        ("STAR Method", "Situation → Task → Action → Result for behavioral questions"),
        ("Quantify Impact", "Use numbers: '30% faster', '100K records', '94% accuracy'"),
        ("Know Your Projects", "Be ready to explain every project in depth"),
        ("Ask Questions", "Prepare 2-3 questions for the interviewer"),
    ]
    t_cols = st.columns(2)
    for i, (title, desc) in enumerate(tips):
        with t_cols[i % 2]:
            st.markdown(f"""
            <div style="background:#1e293b;border:1px solid #334155;border-radius:8px;
                        padding:12px;margin-bottom:8px;">
                <div style="color:#38bdf8;font-weight:600;font-size:13px;margin-bottom:4px">💡 {title}</div>
                <div style="color:#94a3b8;font-size:12px">{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.session_state.completed_steps.add("Interview Prep")
    nav_button("Score My Resume", "⭐ Resume Score")
