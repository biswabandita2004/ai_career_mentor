# 🎯 AI Career Mentor (Groq Edition)

A full-stack AI-powered career guidance app built with **Streamlit + Groq API** (free, very fast LLM inference).

## 📁 Project Structure

```
ai_career_mentor/
├── app.py                  # Main entry point + sidebar routing
├── requirements.txt
├── utils/
│   └── helpers.py          # Groq API wrapper + shared UI components
└── pages/
    ├── p1_resume.py        # Resume upload + full pipeline trigger
    ├── p2_skills.py        # Skill extraction + radar/donut charts
    ├── p3_gaps.py          # Missing skills detection + priority buckets
    ├── p4_courses.py       # Course recommendations + timeline
    ├── p5_jobs.py          # Job matching + fit score charts
    ├── p6_interview.py     # Interview Q&A with AI feedback
    ├── p7_score.py         # Resume scoring with breakdown
    ├── p8_salary.py        # Salary estimation + market data
    └── p9_chatbot.py       # AI career advisor chatbot (streaming)
```

## 🚀 How to run

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Get a FREE Groq API key
1. Go to **https://console.groq.com**
2. Sign up with Google/GitHub (free, instant, no credit card)
3. Click **"API Keys"** in the left sidebar
4. Click **"Create API Key"**
5. Copy the key — it looks like `gsk_xxxxxxxxxxxxxxxxxxxx`

### Step 3 — Run the app
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

### Step 4 — Paste your key
Paste your `gsk_...` key into the **sidebar** input box. That's it!

## 🆓 Why Groq?
- **100% free** — no credit card needed, generous free tier
- **Extremely fast** — runs Llama 3.3 70B at ~500+ tokens/sec
- Uses the model **llama-3.3-70b-versatile** under the hood

## ✨ Features

| Stage | What it does |
|-------|-------------|
| 📄 Resume Upload | PDF/text input, triggers all 8 AI pipelines in one click |
| 🔧 Skill Extraction | Categorized skills with radar + donut charts |
| ⚠️ Skill Gaps | Missing skills ranked by market demand with priority buckets |
| 📚 Course Recs | Named courses with platform, duration, learning timeline |
| 💼 Job Matches | 6 matched roles with fit scores and comparison bar chart |
| 🎤 Interview Prep | Study mode + Practice mode with AI answer feedback |
| ⭐ Resume Score | 4-dimension scoring (Overall, ATS, Clarity, Impact) |
| 💰 Salary Estimate | Market ranges by experience level + salary booster tips |
| 🤖 AI Chatbot | Streaming chatbot with full resume context |

## 🛠 Tech Stack
- **Frontend:** Streamlit + custom CSS
- **AI:** Groq API (Llama 3.3 70B)
- **Charts:** Plotly (radar, bar, donut, range charts)
- **PDF parsing:** pdfplumber
- **Language:** Python 3.10+

## ❓ Troubleshooting

**"Invalid API Key" error** → Double-check you copied the full key starting with `gsk_`

**Rate limit error** → Free tier has limits; wait a minute and retry

**ModuleNotFoundError** → Run `pip install -r requirements.txt` again, make sure you're in the project folder
