import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import section_header, render_pipeline, nav_button, call_claude, parse_json_response
import plotly.graph_objects as go


def parse_lpa(s: str) -> tuple:
    """Parse '4–7 LPA' → (4, 7)"""
    import re
    nums = re.findall(r"\d+", str(s).replace("₹", "").replace(",", ""))
    if len(nums) >= 2:
        return int(nums[0]), int(nums[1])
    elif len(nums) == 1:
        v = int(nums[0])
        return v, v + 3
    return (4, 7)


def render():
    render_pipeline(st.session_state.completed_steps)
    section_header("💰", "Salary Estimate",
                   "Market compensation data for your skills, role, and experience level.")

    if not st.session_state.salary:
        st.warning("⚠️ Complete the Resume Upload step first.")
        if st.button("← Go to Resume Upload"):
            st.session_state.current_step = "📄 Resume Upload"
            st.rerun()
        return

    sal = st.session_state.salary
    role = st.session_state.target_role or "AI/ML Engineer"

    entry_lo, entry_hi  = parse_lpa(sal.get("entry",  "4–7"))
    mid_lo,   mid_hi    = parse_lpa(sal.get("mid",    "10–18"))
    senior_lo, senior_hi = parse_lpa(sal.get("senior", "22–40"))

    demand = sal.get("demand", "High")
    demand_color = {"High": "#22c55e", "Medium": "#f59e0b", "Low": "#ef4444"}.get(demand, "#38bdf8")

    # Summary cards
    st.markdown(f"""
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px;">
        <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                    padding:16px 20px;flex:1;min-width:130px;text-align:center;">
            <div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.5px">Entry Level</div>
            <div style="font-size:22px;font-weight:700;color:#38bdf8;margin:6px 0">₹{entry_lo}–{entry_hi}</div>
            <div style="font-size:11px;color:#64748b">LPA · 0–2 yrs</div>
        </div>
        <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                    padding:16px 20px;flex:1;min-width:130px;text-align:center;">
            <div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.5px">Mid Level</div>
            <div style="font-size:22px;font-weight:700;color:#7c3aed;margin:6px 0">₹{mid_lo}–{mid_hi}</div>
            <div style="font-size:11px;color:#64748b">LPA · 2–5 yrs</div>
        </div>
        <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                    padding:16px 20px;flex:1;min-width:130px;text-align:center;">
            <div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.5px">Senior Level</div>
            <div style="font-size:22px;font-weight:700;color:#059669;margin:6px 0">₹{senior_lo}–{senior_hi}</div>
            <div style="font-size:11px;color:#64748b">LPA · 5+ yrs</div>
        </div>
        <div style="background:#1e293b;border:1px solid #334155;border-radius:10px;
                    padding:16px 20px;flex:1;min-width:130px;text-align:center;">
            <div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.5px">Market Demand</div>
            <div style="font-size:22px;font-weight:700;color:{demand_color};margin:6px 0">{demand}</div>
            <div style="font-size:11px;color:#64748b">{role}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Range bar chart
    categories = ["Entry (0–2 yrs)", "Mid (2–5 yrs)", "Senior (5+ yrs)"]
    lows = [entry_lo, mid_lo, senior_lo]
    highs = [entry_hi, mid_hi, senior_hi]
    colors = ["#2563eb", "#7c3aed", "#059669"]

    fig = go.Figure()
    for i, (cat, lo, hi, color) in enumerate(zip(categories, lows, highs, colors)):
        fig.add_trace(go.Bar(
            name=cat, x=[hi - lo], y=[cat], orientation="h",
            base=lo, marker_color=color,
            text=f"₹{lo}–{hi} LPA", textposition="inside",
            textfont=dict(color="white", size=13)
        ))
    fig.update_layout(
        barmode="stack", showlegend=False,
        xaxis=dict(title="LPA (Lakhs Per Annum)", color="#94a3b8",
                   gridcolor="#1e293b", tickformat="₹,.0f"),
        yaxis=dict(color="#e2e8f0", tickfont_size=13),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=220, margin=dict(t=10, b=40, l=10, r=20), font_color="#e2e8f0"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Salary booster skills
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🚀 Salary-boosting skills to learn**")
        boosters = ["LLM Fine-tuning", "MLOps/Kubeflow", "Apache Spark", "LangChain",
                    "System Design", "Cloud Certifications"]
        for b in boosters:
            st.markdown(f"""
            <div style="background:#1e3a5f22;border:1px solid #1e40af33;border-radius:6px;
                        padding:6px 10px;margin-bottom:5px;color:#60a5fa;font-size:13px">
                ↑ {b}
            </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("**🏢 Top hiring companies**")
        companies = sal.get("top_companies", ["Google", "Microsoft", "Flipkart", "Swiggy", "Fractal", "PhonePe"])
        for c in companies:
            st.markdown(f"""
            <div style="background:#1e293b;border:1px solid #334155;border-radius:6px;
                        padding:6px 10px;margin-bottom:5px;color:#e2e8f0;font-size:13px">
                🏢 {c}
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    notes = sal.get("notes", "")
    if notes:
        st.info(f"📊 **Market Insight:** {notes}")

    # Refresh
    if st.button("🔄 Refresh salary data"):
        with st.spinner("Fetching market data..."):
            try:
                raw = call_claude(
                    f"Estimate salary ranges in India for a {role} with skills: {', '.join(st.session_state.skills[:8])}.\n"
                    f"Return JSON only: {{\"entry\":\"X–Y LPA\",\"mid\":\"A–B LPA\",\"senior\":\"C–D LPA\","
                    f"\"demand\":\"High/Medium/Low\",\"top_companies\":[\"c1\",\"c2\",\"c3\",\"c4\",\"c5\"],"
                    f"\"notes\":\"2-3 sentence insight\"}}",
                    system="You are a compensation analyst. Return only valid JSON, no markdown."
                )
                st.session_state.salary = parse_json_response(raw)
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")
    st.session_state.completed_steps.add("Salary Estimate")
    nav_button("Open AI Chatbot", "🤖 AI Chatbot")
