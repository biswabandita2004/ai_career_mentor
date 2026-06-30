import streamlit as st

st.set_page_config(
    page_title="AI Career Mentor",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Sidebar styling */
[data-testid="stSidebar"] { background: #0f172a; }
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .sidebar-title {
    font-size: 20px; font-weight: 700; color: #38bdf8 !important;
    padding: 10px 0 4px; border-bottom: 1px solid #1e3a5f; margin-bottom: 12px;
}
[data-testid="stSidebar"] .sidebar-sub {
    font-size: 12px; color: #94a3b8 !important; margin-bottom: 16px;
}

/* Step nav buttons */
div.step-nav button {
    width: 100%; text-align: left; background: transparent;
    border: 1px solid #1e3a5f; border-radius: 8px;
    padding: 8px 12px; margin-bottom: 4px; cursor: pointer;
    color: #cbd5e1; font-size: 13px; transition: all 0.2s;
}
div.step-nav button:hover { background: #1e3a5f; }

/* Metric cards */
.metric-row { display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0; }
.metric-card {
    background: linear-gradient(135deg, #1e3a5f 0%, #0f2744 100%);
    border: 1px solid #2563eb33; border-radius: 12px;
    padding: 16px 20px; flex: 1; min-width: 140px;
}
.metric-card .label { font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }
.metric-card .value { font-size: 24px; font-weight: 700; color: #38bdf8; margin-top: 4px; }
.metric-card .sub { font-size: 12px; color: #64748b; margin-top: 2px; }

/* Tags */
.tag-container { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
.tag {
    display: inline-block; padding: 4px 12px; border-radius: 20px;
    font-size: 12px; font-weight: 500;
}
.tag-blue { background: #1e40af22; color: #60a5fa; border: 1px solid #1e40af44; }
.tag-red  { background: #7f1d1d22; color: #f87171; border: 1px solid #7f1d1d44; }
.tag-green{ background: #14532d22; color: #4ade80; border: 1px solid #14532d44; }
.tag-amber{ background: #78350f22; color: #fbbf24; border: 1px solid #78350f44; }

/* Section header */
.section-header {
    display: flex; align-items: center; gap: 10px;
    font-size: 20px; font-weight: 700; margin-bottom: 4px; color: #f1f5f9;
}
.section-desc { color: #64748b; font-size: 14px; margin-bottom: 20px; }

/* Score bars */
.score-bar-wrap { margin: 8px 0; }
.score-bar-label { display: flex; justify-content: space-between; font-size: 13px; color: #94a3b8; margin-bottom: 4px; }
.score-bar-bg { height: 8px; background: #1e293b; border-radius: 4px; overflow: hidden; }
.score-bar-fill { height: 100%; border-radius: 4px; background: linear-gradient(90deg, #2563eb, #38bdf8); }

/* Chat bubbles */
.chat-user {
    background: #1e40af22; border: 1px solid #1e40af44;
    border-radius: 12px 12px 4px 12px; padding: 10px 14px;
    margin: 6px 0; margin-left: 20%; font-size: 14px; color: #bfdbfe;
}
.chat-ai {
    background: #1e293b; border: 1px solid #334155;
    border-radius: 12px 12px 12px 4px; padding: 10px 14px;
    margin: 6px 0; margin-right: 20%; font-size: 14px; color: #e2e8f0;
}

/* Pipeline progress */
.pipeline { display: flex; gap: 0; align-items: center; flex-wrap: wrap; margin: 0 0 20px; }
.pip-step {
    display: flex; align-items: center; gap: 4px;
    padding: 6px 10px; border-radius: 20px; font-size: 12px; font-weight: 500;
    border: 1px solid #1e3a5f; color: #64748b; margin: 3px;
}
.pip-step.done  { background: #14532d22; color: #4ade80; border-color: #14532d55; }
.pip-step.active{ background: #1e40af22; color: #60a5fa; border-color: #1e40af55; }

/* Streamlit overrides */
.stTextArea textarea { background: #1e293b !important; color: #e2e8f0 !important; border: 1px solid #334155 !important; }
.stTextInput input   { background: #1e293b !important; color: #e2e8f0 !important; border: 1px solid #334155 !important; }
div[data-testid="stExpander"] { background: #1e293b; border: 1px solid #334155; border-radius: 8px; }
.stButton button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
    color: white !important; border: none !important; border-radius: 8px !important;
    font-weight: 600 !important;
}
.stButton button:hover { opacity: 0.9 !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state defaults ───────────────────────────────────────────────────
defaults = {
    "resume_text": "",
    "target_role": "",
    "skills": [],
    "missing_skills": [],
    "courses": "",
    "jobs": "",
    "questions": [],
    "score": None,
    "salary": None,
    "chat_history": [],
    "current_step": "📄 Resume Upload",
    "completed_steps": set(),
    "api_key": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar ──────────────────────────────────────────────────────────────────
STEPS = [
    ("📄", "Resume Upload"),
    ("🔧", "Skill Extraction"),
    ("⚠️", "Skill Gaps"),
    ("📚", "Course Recs"),
    ("💼", "Job Matches"),
    ("🎤", "Interview Prep"),
    ("⭐", "Resume Score"),
    ("💰", "Salary Estimate"),
    ("🤖", "AI Chatbot"),
]

with st.sidebar:
    st.markdown('<div class="sidebar-title">🎯 AI Career Mentor</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Your AI-powered career companion</div>', unsafe_allow_html=True)

    api_key = st.text_input("Groq API Key", type="password",
                             value=st.session_state.api_key,
                             placeholder="gsk_...")
    if api_key:
        st.session_state.api_key = api_key

    st.markdown("---")
    st.markdown("**Navigation**")
    for icon, name in STEPS:
        full = f"{icon} {name}"
        done = name in st.session_state.completed_steps
        active = st.session_state.current_step == full
        label = f"{'✅' if done else icon} {name}"
        if st.button(label, key=f"nav_{name}", use_container_width=True):
            st.session_state.current_step = full
            st.rerun()

    st.markdown("---")
    completed = len(st.session_state.completed_steps)
    total_steps = len(STEPS)
    progress_value = min(completed / total_steps, 1.0)
    st.progress(progress_value, text=f"{completed}/{total_steps} stages complete")

    if st.button("🔄 Reset All", use_container_width=True):
        for k, v in defaults.items():
            st.session_state[k] = v if not isinstance(v, set) else set()
        st.rerun()

# ── Page router ──────────────────────────────────────────────────────────────
step = st.session_state.current_step

if "Resume Upload"   in step: from pages import p1_resume;   p1_resume.render()
elif "Skill Extract" in step: from pages import p2_skills;   p2_skills.render()
elif "Skill Gap"     in step: from pages import p3_gaps;     p3_gaps.render()
elif "Course"        in step: from pages import p4_courses;  p4_courses.render()
elif "Job"           in step: from pages import p5_jobs;     p5_jobs.render()
elif "Interview"     in step: from pages import p6_interview;p6_interview.render()
elif "Score"         in step: from pages import p7_score;    p7_score.render()
elif "Salary"        in step: from pages import p8_salary;   p8_salary.render()
elif "Chatbot"       in step: from pages import p9_chatbot;  p9_chatbot.render()
