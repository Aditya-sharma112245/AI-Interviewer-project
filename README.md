# AI Interviewer 🎯

A smart mock interview app powered by **Mistral AI**, **LangChain**, and **Streamlit**.  
Upload your resume, paste a job description, pick a persona, and get grilled — then see exactly how you did.

---

## Features

- 📄 **Resume-aware questions** — reads your resume, asks about *your* projects and experience
- 🎭 **3 Interviewer Personas** — Encouraging Coach, Hardcore Tech Lead, FAANG Recruiter
- 💡 **Smart hint system** — stuck on a question? get a nudge without spoiling the answer
- 📊 **Performance dashboard** — radar chart scoring across 5 dimensions
- 📋 **Per-question feedback** — your answer vs. what an ideal answer looks like
- ⬇️ **Downloadable PDF report** — take your feedback with you

---

## Stack

- **LangChain** — `ChatMistralAI`, `ChatPromptTemplate`, `StrOutputParser`, `JsonOutputParser`
- **Chroma DB** — vector store for resume RAG
- **Streamlit** — UI
- **Plotly** — radar charts
- **FPDF2** — PDF report generation

---

## Setup

```bash
# 1. Clone and go into the project
cd ai-interviewer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your Mistral API key to .env
#    Get a free key at https://console.mistral.ai
echo "MISTRAL_API_KEY=your_key_here" > .env

# 4. Run
streamlit run app.py
```

That's it. No other config needed.

---

## Project Structure

```
ai-interviewer/
├── app.py            # Main Streamlit UI (setup → interview → results)
├── interviewer.py    # LangChain chains for question generation + hints
├── evaluator.py      # Structured evaluation using JsonOutputParser + Pydantic
├── vector_store.py   # PDF parsing + Chroma vector indexing
├── config.py         # Settings, personas, constants
├── requirements.txt
└── .env              # Your API key (never commit this)
```
