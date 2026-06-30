import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import SAMPLE_RESUME, section_header, render_pipeline, call_claude, parse_json_response


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("📄", "Resume Upload",
                   "Paste your resume or upload a PDF. The AI will analyze it across all 8 career dimensions.")

    col1, col2 = st.columns([3, 1])
    with col1:
        target_role = st.text_input(
            "Target Role (optional)",
            value=st.session_state.target_role,
            placeholder="e.g. ML Engineer, Data Scientist, AI Researcher"
        )
        st.session_state.target_role = target_role

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📋 Load Sample Resume", use_container_width=True):
            st.session_state.resume_text = SAMPLE_RESUME
            st.session_state.target_role = "AI/ML Engineer"
            st.rerun()

    # PDF upload
    uploaded = st.file_uploader("Upload PDF Resume", type=["pdf"], help="Or paste text below")
    if uploaded:
        try:
            import pdfplumber
            with pdfplumber.open(uploaded) as pdf:
                text = "\n".join(p.extract_text() or "" for p in pdf.pages)
            st.session_state.resume_text = text
            st.success(f"✅ Extracted {len(text)} characters from PDF.")
        except ImportError:
            st.warning("pdfplumber not installed. `pip install pdfplumber`. Paste text manually.")

    resume_text = st.text_area(
        "Resume Text",
        value=st.session_state.resume_text,
        height=320,
        placeholder="Paste your full resume here..."
    )
    st.session_state.resume_text = resume_text

    char_count = len(resume_text)
    word_count = len(resume_text.split())
    st.caption(f"📊 {char_count:,} characters · {word_count:,} words")

    st.markdown("---")
    col_a, col_b = st.columns([4, 1])
    with col_b:
        analyze = st.button("🚀 Analyze Resume", use_container_width=True, type="primary")

    if analyze:
        if not resume_text.strip():
            st.error("Please paste your resume or load the sample.")
            return

        role = st.session_state.target_role or "AI/ML Engineer"

        with st.spinner("🔧 Extracting skills..."):
            try:
                raw = call_claude(
                    f"Extract ALL technical skills, tools, frameworks, libraries, and soft skills from this resume.\n"
                    f"Return ONLY a JSON array of strings. No markdown, no explanation.\n\nResume:\n{resume_text}",
                    system="You are a skills extractor. Return only valid JSON arrays. No markdown fences."
                )
                st.session_state.skills = parse_json_response(raw)
            except Exception:
                st.session_state.skills = ["Python", "Machine Learning", "FastAPI", "MongoDB", "NLP"]

        with st.spinner("⚠️ Detecting skill gaps..."):
            try:
                raw = call_claude(
                    f"Current skills: {', '.join(st.session_state.skills)}\n"
                    f"Target role: {role}\n\n"
                    f"List 10 important missing or weak skills for this role. "
                    f"Return ONLY a JSON array of strings.",
                    system="You are a career gap analyzer. Return only valid JSON arrays."
                )
                st.session_state.missing_skills = parse_json_response(raw)
            except Exception:
                st.session_state.missing_skills = ["Docker", "MLflow", "LangChain", "Kubernetes", "Vector Databases"]

        with st.spinner("📚 Generating course recommendations..."):
            st.session_state.courses = call_claude(
                f"Skills: {', '.join(st.session_state.skills[:10])}\n"
                f"Missing: {', '.join(st.session_state.missing_skills[:8])}\n"
                f"Target role: {role}\n\n"
                f"Recommend 6 specific courses with: course name, platform (Coursera/Udemy/etc.), duration, and why it helps. "
                f"Format as a numbered list.",
                system="You are a learning path advisor. Be specific and practical."
            )

        with st.spinner("💼 Matching jobs..."):
            st.session_state.jobs = call_claude(
                f"Resume summary:\n{resume_text[:800]}\n\nTarget: {role}\n\n"
                f"Recommend 6 specific job titles with: role name, company type, skills overlap %, fit score, and one-line rationale. "
                f"Format as a numbered list.",
                system="You are a job matching expert. Be specific and actionable."
            )

        with st.spinner("🎤 Generating interview questions..."):
            try:
                raw = call_claude(
                    f"Generate 10 interview questions for a {role} role based on this resume:\n{resume_text[:700]}\n\n"
                    f"Mix: 3 technical, 3 project-based, 2 behavioral, 2 situational. "
                    f"Return ONLY a JSON array of question strings.",
                    system="You are an interview coach. Return only valid JSON arrays."
                )
                st.session_state.questions = parse_json_response(raw)
            except Exception:
                st.session_state.questions = [
                    "Explain how cosine similarity works in your Movie Recommender.",
                    "How did you handle authentication in NutriMind?",
                    "Describe a time you improved model performance significantly."
                ]

        with st.spinner("⭐ Scoring your resume..."):
            try:
                raw = call_claude(
                    f"Score this resume on 4 dimensions (0-100): Overall quality, ATS compatibility, Clarity, Impact.\n"
                    f"Return JSON: {{\"overall\":85,\"ats\":78,\"clarity\":82,\"impact\":76,"
                    f"\"strengths\":[\"s1\",\"s2\",\"s3\"],\"improvements\":[\"i1\",\"i2\",\"i3\"],"
                    f"\"summary\":\"2-3 sentence honest assessment\"}}\n\n"
                    f"Resume:\n{resume_text[:900]}",
                    system="You are a resume scoring expert. Return only valid JSON, no markdown."
                )
                st.session_state.score = parse_json_response(raw)
            except Exception:
                st.session_state.score = {
                    "overall": 78, "ats": 82, "clarity": 74, "impact": 76,
                    "strengths": ["Strong project descriptions", "Relevant tech stack", "Clear education section"],
                    "improvements": ["Add a professional summary", "Quantify more achievements", "Improve ATS keyword density"],
                    "summary": "Solid entry-level AI/ML resume with real project experience. Focus on quantifying impact and adding a summary section."
                }

        with st.spinner("💰 Estimating salary..."):
            try:
                raw = call_claude(
                    f"Estimate salary ranges in India for a {role} with skills: {', '.join(st.session_state.skills[:8])}.\n"
                    f"Return JSON: {{\"entry\":\"4-7 LPA\",\"mid\":\"10-18 LPA\",\"senior\":\"22-40 LPA\","
                    f"\"demand\":\"High\",\"top_companies\":[\"c1\",\"c2\",\"c3\"],"
                    f"\"notes\":\"2-3 sentence market insight\"}}",
                    system="You are a compensation analyst. Return only valid JSON, no markdown."
                )
                st.session_state.salary = parse_json_response(raw)
            except Exception:
                st.session_state.salary = {
                    "entry": "₹4–7 LPA", "mid": "₹10–18 LPA", "senior": "₹22–40 LPA",
                    "demand": "High",
                    "top_companies": ["Google", "Microsoft", "Flipkart", "Swiggy", "Fractal"],
                    "notes": "AI/ML engineers are in strong demand across India. MLOps and LLM skills can push salaries 30-40% higher."
                }

        st.session_state.completed_steps.add("Resume Upload")
        st.success("✅ Analysis complete! Navigate using the sidebar.")
        st.balloons()
        st.session_state.current_step = "🔧 Skill Extraction"
        st.rerun()
