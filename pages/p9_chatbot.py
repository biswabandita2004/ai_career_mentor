import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, call_claude_stream


SYSTEM_PROMPT = """You are an expert AI Career Mentor with deep knowledge of:
- AI/ML engineering careers and hiring
- Resume writing and optimization
- Technical interview preparation
- Salary negotiation
- Learning paths and upskilling strategies
- Job market trends in India and globally

You have access to the user's resume context and career data. Be:
- Specific and actionable (not generic advice)
- Warm and encouraging
- Honest about gaps and how to fix them
- Brief — 3-5 sentences per response unless asked for more

Always personalize your advice based on the resume context provided."""


QUICK_PROMPTS = [
    "How can I improve my resume score?",
    "What's the best learning path for me?",
    "How should I prepare for ML interviews?",
    "Which job matches my profile best?",
    "How can I negotiate a higher salary?",
    "What projects should I add to my portfolio?",
    "How do I explain my projects in interviews?",
    "Should I pursue certifications?",
]


def build_context() -> str:
    ctx_parts = []
    if st.session_state.resume_text:
        ctx_parts.append(f"Resume summary:\n{st.session_state.resume_text[:600]}")
    if st.session_state.skills:
        ctx_parts.append(f"Current skills: {', '.join(st.session_state.skills[:12])}")
    if st.session_state.missing_skills:
        ctx_parts.append(f"Skill gaps: {', '.join(st.session_state.missing_skills[:8])}")
    if st.session_state.target_role:
        ctx_parts.append(f"Target role: {st.session_state.target_role}")
    if st.session_state.score:
        s = st.session_state.score
        ctx_parts.append(f"Resume score: {s.get('overall',0)}/100 overall, {s.get('ats',0)}/100 ATS")
    if st.session_state.salary:
        sal = st.session_state.salary
        ctx_parts.append(f"Salary range: {sal.get('entry','?')} entry, {sal.get('mid','?')} mid-level")
    return "\n".join(ctx_parts)


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("🤖", "AI Career Advisor",
                   "Ask anything about your resume, career path, interviews, or salary negotiation.")

    # Chat display
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown("""
            <div style="background:#1e293b;border:1px solid #334155;border-radius:12px 12px 12px 4px;
                        padding:12px 16px;margin:6px 0;font-size:14px;color:#e2e8f0;max-width:80%">
                👋 Hi! I'm your AI career mentor. I've analyzed your resume and I'm ready to give you
                personalized career advice. What would you like to know?
            </div>""", unsafe_allow_html=True)

        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"""
                <div style="background:#1e40af22;border:1px solid #1e40af44;border-radius:12px 12px 4px 12px;
                            padding:10px 14px;margin:6px 0;margin-left:20%;font-size:14px;color:#bfdbfe">
                    {msg["content"]}
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="background:#1e293b;border:1px solid #334155;border-radius:12px 12px 12px 4px;
                            padding:10px 14px;margin:6px 0;margin-right:20%;font-size:14px;color:#e2e8f0;
                            white-space:pre-wrap;line-height:1.6">
                    🤖 {msg["content"]}
                </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Quick prompt buttons
    st.markdown("**Quick questions:**")
    cols = st.columns(4)
    for i, prompt in enumerate(QUICK_PROMPTS):
        with cols[i % 4]:
            if st.button(prompt, key=f"qp_{i}", use_container_width=True):
                _send_message(prompt)
                st.rerun()

    st.markdown("---")

    # Input row
    col_inp, col_btn = st.columns([5, 1])
    with col_inp:
        user_input = st.text_input(
            "Ask anything...",
            key="chat_input",
            placeholder="e.g. How can I stand out for ML Engineer roles?",
            label_visibility="collapsed"
        )
    with col_btn:
        send = st.button("Send ↗", use_container_width=True, type="primary")

    if send and user_input.strip():
        _send_message(user_input.strip())
        st.rerun()

    # Clear button
    if st.session_state.chat_history:
        if st.button("🗑️ Clear chat"):
            st.session_state.chat_history = []
            st.rerun()

    st.session_state.completed_steps.add("AI Chatbot")


def _send_message(user_msg: str):
    context = build_context()
    st.session_state.chat_history.append({"role": "user", "content": user_msg})

    # Build messages for API
    system = SYSTEM_PROMPT
    if context:
        system += f"\n\n---\nUser's career context:\n{context}"

    messages = []
    for turn in st.session_state.chat_history[-10:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    # Stream response
    with st.spinner("🤖 Thinking..."):
        reply_chunks = []
        try:
            for chunk in call_claude_stream("", system=system, history=messages):
                reply_chunks.append(chunk)
        except Exception as e:
            reply_chunks = [f"Sorry, I hit an error: {str(e)}"]

    reply = "".join(reply_chunks)
    st.session_state.chat_history.append({"role": "assistant", "content": reply})
