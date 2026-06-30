import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, tag_html, nav_button
import plotly.express as px
import plotly.graph_objects as go


# Skill categories for smart grouping
SKILL_CATEGORIES = {
    "Languages": ["Python", "R", "Java", "JavaScript", "C++", "C", "SQL", "Scala", "Go", "Rust", "TypeScript"],
    "ML / AI": ["Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Reinforcement Learning",
                 "Supervised Learning", "Unsupervised Learning", "Neural Networks", "Transformers", "LLMs",
                 "Generative AI", "RAG", "Fine-tuning"],
    "Frameworks": ["TensorFlow", "PyTorch", "Scikit-learn", "Keras", "HuggingFace", "LangChain", "XGBoost",
                    "LightGBM", "FastAI", "OpenCV"],
    "Data": ["Pandas", "NumPy", "Matplotlib", "Seaborn", "Plotly", "Spark", "Hadoop", "Kafka", "dbt"],
    "APIs & Backend": ["FastAPI", "Flask", "Django", "REST APIs", "GraphQL", "Gemini API", "OpenAI API",
                        "TMDB API", "JWT"],
    "Databases": ["MongoDB", "PostgreSQL", "MySQL", "Redis", "Pinecone", "ChromaDB", "SQLite", "Firebase"],
    "Cloud & MLOps": ["AWS", "GCP", "Azure", "Docker", "Kubernetes", "MLflow", "Airflow", "CI/CD",
                       "GitHub Actions", "DVC"],
    "Tools": ["Git", "GitHub", "VS Code", "Jupyter", "Linux", "Bash"],
}


def categorize_skills(skills: list) -> dict:
    categorized = {cat: [] for cat in SKILL_CATEGORIES}
    categorized["Other"] = []
    skills_lower = {s.lower(): s for s in skills}
    matched = set()
    for cat, keywords in SKILL_CATEGORIES.items():
        for kw in keywords:
            if kw.lower() in skills_lower:
                categorized[cat].append(skills_lower[kw.lower()])
                matched.add(kw.lower())
    for s in skills:
        if s.lower() not in matched:
            categorized["Other"].append(s)
    return {k: v for k, v in categorized.items() if v}


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("🔧", "Skill Extraction",
                   "AI-identified skills from your resume, organized by category.")

    if not st.session_state.skills:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    skills = st.session_state.skills
    categorized = categorize_skills(skills)

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Skills", len(skills))
    col2.metric("Categories", len(categorized))
    col3.metric("ML/AI Skills", len(categorized.get("ML / AI", [])))
    col4.metric("Missing Skills", len(st.session_state.missing_skills))

    st.markdown("---")

    # Donut chart of skill distribution
    col_chart, col_list = st.columns([1, 1])

    with col_chart:
        labels = list(categorized.keys())
        values = [len(v) for v in categorized.values()]
        colors = ["#2563eb", "#7c3aed", "#059669", "#d97706",
                  "#dc2626", "#0891b2", "#4f46e5", "#be185d", "#65a30d"]
        fig = go.Figure(data=[go.Pie(
            labels=labels, values=values, hole=0.55,
            marker_colors=colors[:len(labels)],
            textinfo="label+percent", textfont_size=12,
        )])
        fig.update_layout(
            showlegend=False, height=320, margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0"
        )
        fig.add_annotation(text=f"<b>{len(skills)}</b><br>Skills", x=0.5, y=0.5,
                           font_size=16, showarrow=False, font_color="#38bdf8")
        st.plotly_chart(fig, use_container_width=True)

    with col_list:
        st.markdown("**Skills by category**")
        for cat, items in categorized.items():
            color_map = {
                "Languages": "blue", "ML / AI": "amber", "Frameworks": "green",
                "Data": "blue", "APIs & Backend": "green", "Databases": "amber",
                "Cloud & MLOps": "red", "Tools": "blue", "Other": "blue"
            }
            with st.expander(f"{cat} ({len(items)})", expanded=cat in ["ML / AI", "Languages"]):
                st.markdown(tag_html(items, color_map.get(cat, "blue")), unsafe_allow_html=True)

    # Skill strength radar
    st.markdown("---")
    st.markdown("**Skill coverage by area**")
    AREA_MAX = {"Languages": 6, "ML / AI": 10, "Frameworks": 6, "Data": 5,
                "APIs & Backend": 5, "Databases": 4, "Cloud & MLOps": 6, "Tools": 4}
    areas = list(AREA_MAX.keys())
    scores = [min(100, round(len(categorized.get(a, [])) / AREA_MAX[a] * 100)) for a in areas]
    fig2 = go.Figure(go.Scatterpolar(
        r=scores + [scores[0]], theta=areas + [areas[0]],
        fill="toself", line_color="#38bdf8",
        fillcolor="rgba(56,189,248,0.15)"
    ))
    fig2.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100], tickfont_color="#64748b",
                                   gridcolor="#334155", linecolor="#334155"),
                   angularaxis=dict(tickfont_color="#e2e8f0", gridcolor="#1e293b")),
        paper_bgcolor="rgba(0,0,0,0)", height=380, margin=dict(t=20, b=20, l=40, r=40),
        font_color="#e2e8f0", showlegend=False
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.session_state.completed_steps.add("Skill Extraction")
    nav_button("View Skill Gaps", "⚠️ Skill Gaps")
