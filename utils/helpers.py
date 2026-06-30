from groq import Groq
import json
import streamlit as st
import re

GROQ_MODEL = "llama-3.3-70b-versatile"  # Fast, free, powerful

SAMPLE_RESUME = """Name: Biswabandita Mahunta
Email: biswabandita@email.com | LinkedIn: linkedin.com/in/biswabandita
Location: Hyderabad, India

EDUCATION
B.Tech in Computer Science (AI & ML), JNTU Hyderabad, 2024 — CGPA: 8.4/10

SKILLS
Python, Machine Learning, Deep Learning, NLP, TensorFlow, Scikit-learn,
Pandas, NumPy, FastAPI, MongoDB, Git, REST APIs, Gemini API, TMDB API

PROJECTS
Movie Recommender System
- Content-based filtering using cosine similarity and the TMDB API
- Processed 5000+ movies; achieved 91% recommendation relevance score
- Tech: Python, Scikit-learn, Pandas, Flask

NutriMind (AI Nutrition App)
- Full-stack nutrition advisor using Gemini API for meal analysis
- FastAPI backend, JWT authentication, MongoDB storage
- Supports 50+ dietary goals and tracks macros

EXPERIENCE
AI/ML Intern — TechSpark Solutions, Hyderabad (Jan 2024 – May 2024)
- Built classification models with 94% accuracy for customer churn prediction
- Preprocessed 100K+ records using Pandas; deployed API via FastAPI
- Reduced model inference time by 30% through optimization

CERTIFICATIONS
- Google ML Crash Course
- DeepLearning.AI: Deep Learning Specialization (Coursera)
- AWS Cloud Practitioner Essentials
"""


def get_client():
    key = st.session_state.get("api_key", "")
    if not key:
        st.error("⚠️ Please enter your Groq API key in the sidebar.")
        st.stop()
    return Groq(api_key=key)


def call_claude(prompt: str, system: str = "", max_tokens: int = 1500) -> str:
    """Call Groq API (same interface as before, just renamed internally)."""
    client = get_client()
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.7,
    )
    return response.choices[0].message.content


def call_claude_stream(prompt: str, system: str = "", history=None, max_tokens: int = 1000):
    """Stream response from Groq; yields text chunks."""
    client = get_client()
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    if history:
        messages.extend(history)
    else:
        messages.append({"role": "user", "content": prompt})

    stream = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.7,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def parse_json_response(raw: str):
    cleaned = re.sub(r"```(?:json)?", "", raw).replace("```", "").strip()
    return json.loads(cleaned)


def render_pipeline(completed_steps):
    STEPS = [
        "Resume Upload", "Skill Extraction", "Skill Gaps",
        "Course Recs", "Job Matches", "Interview Prep",
        "Resume Score", "Salary Estimate", "AI Chatbot",
    ]
    html = '<div class="pipeline">'
    for s in STEPS:
        if s in completed_steps:
            cls = "done"
        elif s == st.session_state.current_step.split(" ", 1)[-1]:
            cls = "active"
        else:
            cls = ""
        html += f'<span class="pip-step {cls}">{"✓" if cls=="done" else "●"} {s}</span>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def section_header(icon: str, title: str, desc: str):
    st.markdown(
        f'<div class="section-header">{icon} {title}</div>'
        f'<div class="section-desc">{desc}</div>',
        unsafe_allow_html=True,
    )


def tag_html(items: list, color: str = "blue") -> str:
    tags = "".join(f'<span class="tag tag-{color}">{i}</span>' for i in items)
    return f'<div class="tag-container">{tags}</div>'


def score_bar(label: str, value: int, color: str = "#38bdf8"):
    st.markdown(f"""
    <div class="score-bar-wrap">
      <div class="score-bar-label"><span>{label}</span><span>{value}/100</span></div>
      <div class="score-bar-bg">
        <div class="score-bar-fill" style="width:{value}%; background:linear-gradient(90deg,{color},{color}aa)"></div>
      </div>
    </div>""", unsafe_allow_html=True)


def metric_cards(cards: list):
    html = '<div class="metric-row">'
    for label, value, sub in cards:
        html += f"""<div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            <div class="sub">{sub}</div>
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def nav_button(label: str, next_step: str):
    if st.button(f"{label} →", use_container_width=False):
        st.session_state.current_step = next_step
        st.rerun()
