import streamlit as st
import plotly.graph_objects as go
from fpdf import FPDF

from config import PERSONAS, ROLES, INTERVIEW_STAGES, MAX_QUESTIONS, RATING_STYLES
from pdf_parser import extract_text_from_pdf, get_resume_context
from interviewer import (
    get_next_question, get_hint, get_current_stage,
    analyze_resume_gaps, get_quick_rating, get_followup_question
)

from evaluator import evaluate_interview
from sessions import save_session, load_all_sessions

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<div class="background-blob-1"></div>
<div class="background-blob-2"></div>
<div class="background-blob-3"></div>

<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Dynamic Background Blobs CSS */
.background-blob-1 {
    position: fixed;
    top: -10%;
    left: -10%;
    width: 50vw;
    height: 50vw;
    background: radial-gradient(circle, rgba(124, 58, 237, 0.15) 0%, rgba(0, 0, 0, 0) 70%);
    border-radius: 50%;
    filter: blur(120px);
    z-index: -999;
    animation: floatBlob1 25s infinite ease-in-out alternate;
    pointer-events: none;
}
.background-blob-2 {
    position: fixed;
    bottom: -15%;
    right: -10%;
    width: 55vw;
    height: 55vw;
    background: radial-gradient(circle, rgba(14, 165, 233, 0.12) 0%, rgba(0, 0, 0, 0) 70%);
    border-radius: 50%;
    filter: blur(140px);
    z-index: -999;
    animation: floatBlob2 30s infinite ease-in-out alternate;
    pointer-events: none;
}
.background-blob-3 {
    position: fixed;
    top: 35%;
    right: 15%;
    width: 35vw;
    height: 35vw;
    background: radial-gradient(circle, rgba(236, 72, 153, 0.08) 0%, rgba(0, 0, 0, 0) 70%);
    border-radius: 50%;
    filter: blur(110px);
    z-index: -999;
    animation: floatBlob3 20s infinite ease-in-out alternate;
    pointer-events: none;
}

@keyframes floatBlob1 {
    0% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(12%, 18%) scale(1.15); }
    100% { transform: translate(-8%, -8%) scale(0.9); }
}
@keyframes floatBlob2 {
    0% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(-18%, -12%) scale(0.85); }
    100% { transform: translate(8%, 12%) scale(1.1); }
}
@keyframes floatBlob3 {
    0% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(-12%, 12%) scale(1.15); }
    100% { transform: translate(12%, -8%) scale(0.9); }
}

/* Global Reset with Scoped Fonts to Prevent Icon Overlaps */
html, body, p, h1, h2, h3, h4, h5, h6, input, textarea, select, div.stMarkdown, div.stText {
    font-family: 'Outfit', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.stApp {
    background: #0B0B0F !important;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    padding: 2.5rem 3.5rem !important;
    max-width: 1180px;
    animation: fadeIn 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Premium Frosted Glass Cards */
.glass-card {
    background: rgba(18, 18, 24, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 26px;
    margin-bottom: 22px;
    box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.glass-card:hover {
    border-color: rgba(124, 58, 237, 0.28);
    box-shadow: 0 12px 40px 0 rgba(124, 58, 237, 0.06);
    transform: translateY(-2px);
}

/* Role Grid Cards */
.role-card {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 16px;
    padding: 22px 14px;
    text-align: center;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    margin-bottom: 8px;
    cursor: pointer;
}

.role-card:hover {
    transform: translateY(-4px);
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(14, 165, 233, 0.4);
    box-shadow: 0 10px 20px rgba(14, 165, 233, 0.05);
}

.role-card.selected {
    background: linear-gradient(135deg, rgba(124, 58, 237, 0.16) 0%, rgba(14, 165, 233, 0.06) 100%);
    border-color: rgba(124, 58, 237, 0.85);
    box-shadow: 0 0 25px rgba(124, 58, 237, 0.28);
    transform: translateY(-3px);
}

.role-emoji {
    font-size: 2rem;
    margin-bottom: 8px;
    filter: drop-shadow(0 4px 10px rgba(255,255,255,0.1));
}

.role-name {
    font-size: 0.9rem;
    font-weight: 600;
    color: #F1F5F9;
}

/* Stage Timeline */
.stage-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 26px;
    flex-wrap: wrap;
    justify-content: center;
}

.stage-pill {
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 0.78rem;
    font-weight: 600;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: rgba(255, 255, 255, 0.35);
    background: rgba(255, 255, 255, 0.01);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.stage-pill.active {
    background: linear-gradient(135deg, #7C3AED, #0EA5E9);
    color: white;
    border-color: transparent;
    box-shadow: 0 0 15px rgba(124, 58, 237, 0.45);
    animation: activePulse 2s infinite ease-in-out alternate;
}

.stage-pill.done {
    color: rgba(255, 255, 255, 0.55);
    border-color: rgba(16, 185, 129, 0.3);
    background: rgba(16, 185, 129, 0.05);
    text-decoration: line-through;
}

.stage-arrow {
    color: rgba(255, 255, 255, 0.15);
    font-size: 0.8rem;
}

@keyframes activePulse {
    0% { box-shadow: 0 0 8px rgba(124, 58, 237, 0.4); }
    100% { box-shadow: 0 0 20px rgba(124, 58, 237, 0.75), 0 0 8px rgba(14, 165, 233, 0.4); }
}

/* Chat Bubbles */
.chat-wrap {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-bottom: 20px;
}

.bubble-ai {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    animation: slideInLeft 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.bubble-user {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    flex-direction: row-reverse;
    animation: slideInRight 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes slideInLeft {
    from { opacity: 0; transform: translateX(-20px); }
    to { opacity: 1; transform: translateX(0); }
}

@keyframes slideInRight {
    from { opacity: 0; transform: translateX(20px); }
    to { opacity: 1; transform: translateX(0); }
}

.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
    box-shadow: 0 4px 10px rgba(0,0,0,0.25);
}

.avatar-ai {
    background: linear-gradient(135deg, #7C3AED, #5B21B6);
    border: 1px solid rgba(124, 58, 237, 0.3);
}

.avatar-user {
    background: linear-gradient(135deg, #0EA5E9, #0369A1);
    border: 1px solid rgba(14, 165, 233, 0.3);
}

.msg-ai {
    background: rgba(124, 58, 237, 0.08);
    border: 1px solid rgba(124, 58, 237, 0.2);
    border-radius: 0 16px 16px 16px;
    padding: 14px 18px;
    color: #E2E8F0;
    font-size: 0.94rem;
    line-height: 1.65;
    max-width: 80%;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

.msg-user {
    background: rgba(14, 165, 233, 0.08);
    border: 1px solid rgba(14, 165, 233, 0.2);
    border-radius: 16px 0 16px 16px;
    padding: 14px 18px;
    color: #E2E8F0;
    font-size: 0.94rem;
    line-height: 1.65;
    max-width: 80%;
    text-align: right;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

.rating-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 6px;
    letter-spacing: 0.3px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}

/* Score Dashboard */
.score-big {
    font-size: 4.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #7C3AED, #0EA5E9, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
    letter-spacing: -1px;
    filter: drop-shadow(0 4px 12px rgba(124, 58, 237, 0.15));
}

.score-label {
    color: rgba(255, 255, 255, 0.4);
    font-size: 0.85rem;
    font-weight: 500;
    margin-top: 6px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Tags */
.tag-good {
    display: inline-block;
    padding: 5px 14px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.28);
    color: #34D399;
    border-radius: 30px;
    font-size: 0.82rem;
    margin: 4px;
    font-weight: 500;
}

.tag-improve {
    display: inline-block;
    padding: 5px 14px;
    background: rgba(245, 158, 11, 0.1);
    border: 1px solid rgba(245, 158, 11, 0.28);
    color: #FBBF24;
    border-radius: 30px;
    font-size: 0.82rem;
    margin: 4px;
    font-weight: 500;
}

.tag-missing {
    display: inline-block;
    padding: 5px 14px;
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.28);
    color: #F87171;
    border-radius: 30px;
    font-size: 0.82rem;
    margin: 4px;
    font-weight: 500;
}

/* Session History rows */
.session-row {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 16px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.05);
    margin-bottom: 10px;
    transition: all 0.25s ease;
}

.session-row:hover {
    background: rgba(255, 255, 255, 0.04);
    border-color: rgba(255, 255, 255, 0.1);
}

.session-score {
    font-size: 1.25rem;
    font-weight: 800;
    min-width: 55px;
    text-align: center;
}

/* Inputs & Form Elements styling */
.stTextArea > div > div > textarea {
    background: rgba(18, 18, 24, 0.5) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px !important;
    color: #F1F5F9 !important;
    font-family: 'Outfit', sans-serif !important;
    padding: 12px !important;
    transition: all 0.3s ease !important;
}

.stTextArea > div > div > textarea:focus {
    border-color: rgba(124, 58, 237, 0.5) !important;
    box-shadow: 0 0 10px rgba(124, 58, 237, 0.15) !important;
    background: rgba(18, 18, 24, 0.6) !important;
}

/* Dynamic button hover & transitions */
div.stButton > button {
    border-radius: 12px;
    font-weight: 600;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    padding: 8px 18px !important;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 15px rgba(124, 58, 237, 0.15);
    border-color: rgba(124, 58, 237, 0.4) !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #7C3AED, #0EA5E9) !important;
    border: none !important;
    color: white !important;
}

div.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 25px rgba(124, 58, 237, 0.4) !important;
}

/* Clean up Streamlit progress bar */
.stProgress > div > div {
    background: linear-gradient(90deg, #7C3AED, #0EA5E9) !important;
    border-radius: 12px !important;
}

/* Streamlit Expander styling overrides */
div[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.02) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 14px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

div[data-testid="stExpander"]:hover {
    border-color: rgba(124, 58, 237, 0.35) !important;
    box-shadow: 0 4px 15px rgba(124, 58, 237, 0.05) !important;
}

/* Custom Scrollbar for sleek aesthetic */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}
::-webkit-scrollbar-track {
    background: #0B0B0F;
}
::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(124, 58, 237, 0.3);
}
</style>
""", unsafe_allow_html=True)

def safe_int(val, default=0) -> int:
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default

def init_state():
    defaults = {
        "page": "setup",
        "chat_history": [],
        "question_count": 0,
        "total_questions": MAX_QUESTIONS,
        "resume_text": "",
        "role_name": "Backend Engineer",
        "persona": "Encouraging Coach",
        "optional_jd": "",
        "gap_analysis": None,
        "evaluation": None,
        "answer_ratings": [],
        "followup_asked": False,
        "last_ai_question": "",
        "hint_text": "",
        "show_hint": False,
        "session_saved": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

def render_stage_bar(current_stage: str):
    pills = ""
    for i, stage in enumerate(INTERVIEW_STAGES):
        idx = INTERVIEW_STAGES.index(current_stage)
        css = "done" if i < idx else ("active" if i == idx else "")
        pills += f'<span class="stage-pill {css}">{stage}</span>'
        if i < len(INTERVIEW_STAGES) - 1:
            pills += '<span class="stage-arrow">›</span>'
    st.markdown(f'<div class="stage-bar">{pills}</div>', unsafe_allow_html=True)

def render_chat():
    persona_emoji = PERSONAS[st.session_state.persona]["emoji"]
    rating_index = 0
    html = '<div class="chat-wrap">'

    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            html += f"""
            <div class="bubble-ai">
                <div class="avatar avatar-ai">{persona_emoji}</div>
                <div class="msg-ai">{msg['content']}</div>
            </div>"""
        else:
            badge_html = ""
            if rating_index < len(st.session_state.answer_ratings):
                r = st.session_state.answer_ratings[rating_index]
                badge_html = f'<div><span class="rating-badge" style="color:{r["color"]};background:{r["bg"]};border:1px solid {r["border"]};">{r["icon"]} {r["rating"]}</span></div>'
                rating_index += 1

            html += f"""
            <div class="bubble-user">
                <div class="avatar avatar-user">👤</div>
                <div style="display:flex;flex-direction:column;align-items:flex-end;">
                    <div class="msg-user">{msg['content']}</div>
                    {badge_html}
                </div>
            </div>"""

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

def build_radar_chart(ev: dict) -> go.Figure:
    cats = ["Technical", "Communication", "Problem\nSolving", "Job Alignment", "Behavioral"]
    scores = [
        ev.get("technical_score", 0),
        ev.get("communication_score", 0),
        ev.get("problem_solving_score", 0),
        ev.get("job_alignment_score", 0),
        ev.get("behavioral_score", 0),
    ]
    cats_c = cats + [cats[0]]
    scores_c = scores + [scores[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=scores_c, theta=cats_c, fill='toself',
        fillcolor='rgba(168, 85, 247, 0.22)',
        line=dict(color='#A855F7', width=3),
        marker=dict(size=6, color='#0EA5E9')
    ))
    fig.update_layout(
        polar=dict(
            bgcolor='rgba(0,0,0,0)',
            radialaxis=dict(visible=True, range=[0, 10],
                tickfont=dict(color='rgba(255,255,255,0.4)', size=9, family='Outfit'),
                gridcolor='rgba(255,255,255,0.08)', linecolor='rgba(255,255,255,0.1)'),
            angularaxis=dict(
                tickfont=dict(color='rgba(255,255,255,0.85)', size=11, family='Outfit'),
                gridcolor='rgba(255,255,255,0.08)', linecolor='rgba(255,255,255,0.1)')
        ),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        showlegend=False, margin=dict(l=40, r=40, t=30, b=30), height=320
    )
    return fig

def _clean(text: str) -> str:
    """Strip characters that Helvetica (latin-1) can't render."""
    return text.encode("latin-1", errors="replace").decode("latin-1")

def _write_block(pdf: FPDF, text: str, line_height: int = 5):
    """Safe multi_cell wrapper — cleans text and resets left margin."""
    cleaned = _clean(str(text))
    pdf.set_x(pdf.l_margin)
    try:
        pdf.multi_cell(0, line_height, cleaned)
    except Exception:

        pdf.ln(line_height)

def generate_pdf(ev: dict, role_name: str, persona_name: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(124, 58, 237)
    pdf.cell(0, 12, "AI Interviewer - Performance Report", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, f"Role: {role_name}   |   Persona: {persona_name}   |   Score: {safe_int(ev.get('overall_score', 0))}/100", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_draw_color(220, 220, 220)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 8, "Dimension Scores", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for label, key in [("Technical", "technical_score"), ("Communication", "communication_score"),
                        ("Problem Solving", "problem_solving_score"), ("Job Alignment", "job_alignment_score"),
                        ("Behavioral", "behavioral_score")]:
        pdf.cell(0, 6, f"  {label}: {safe_int(ev.get(key, 0))}/10", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Strengths", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for s in ev.get("top_strengths", []):
        pdf.cell(0, 6, _clean(f"  + {s}")[:100], new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Areas to Improve", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for a in ev.get("areas_to_improve", []):
        pdf.cell(0, 6, _clean(f"  - {a}")[:100], new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 8, "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(60, 60, 60)
    _write_block(pdf, ev.get("summary", ""))
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 8, "Question-by-Question Feedback", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    for i, qf in enumerate(ev.get("question_feedbacks", []), 1):
        if not isinstance(qf, dict):
            continue
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(50, 50, 50)
        _write_block(pdf, f"Q{i}: {qf.get('question', '')}")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(80, 80, 80)
        _write_block(pdf, f"Your answer: {qf.get('candidate_answer', '')}")

        pdf.set_text_color(34, 140, 34)
        _write_block(pdf, f"Good: {qf.get('what_was_good', '')}")
        pdf.set_text_color(180, 100, 0)
        _write_block(pdf, f"Improve: {qf.get('what_to_improve', '')}")
        pdf.set_text_color(80, 80, 200)
        _write_block(pdf, f"Ideal: {qf.get('ideal_answer_hint', '')}")
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 5, f"Score: {safe_int(qf.get('score', 0))}/10", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    return bytes(pdf.output())

def show_api_error(e: Exception, context_message: str):
    err_msg = str(e)
    if "429" in err_msg or "rate limit" in err_msg.lower():
        st.error(f"⚠️ **Rate Limit Exceeded (Mistral API)**: The API rate limit has been exceeded. Please wait a minute before trying again. ({context_message})")
    elif "401" in err_msg or "unauthorized" in err_msg.lower() or "api key" in err_msg.lower():
        st.error(f"⚠️ **Authentication Error**: Please check that your Mistral API key in `.env` is correct. ({context_message})")
    else:
        st.error(f"⚠️ **API Connection Error**: Could not connect to Mistral AI. Please check your internet connection or key and try again. ({context_message})")

def page_setup():
    st.markdown("""
    <div style="text-align:center;padding:30px 0 24px 0;">
        <div style="font-size:2.6rem;font-weight:700;background:linear-gradient(135deg,#7C3AED,#0EA5E9);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">
            AI Interviewer
        </div>
        <div style="color:rgba(255,255,255,0.4);font-size:0.95rem;margin-top:6px;">
            Upload your resume · Pick a role · Get grilled
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("##### 🎯 What role are you interviewing for?")
    st.markdown("<br>", unsafe_allow_html=True)

    roles_list = list(ROLES.items())
    cols = st.columns(5)
    for i, (role_name, role_info) in enumerate(roles_list[:5]):
        with cols[i]:
            is_sel = st.session_state.role_name == role_name
            css = "selected" if is_sel else ""
            st.markdown(f"""
            <div class="role-card {css}">
                <div class="role-emoji">{role_info['emoji']}</div>
                <div class="role-name">{role_name}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Select", key=f"role_{role_name}", use_container_width=True):
                st.session_state.role_name = role_name
                st.rerun()

    cols2 = st.columns(5)
    for i, (role_name, role_info) in enumerate(roles_list[5:]):
        with cols2[i]:
            is_sel = st.session_state.role_name == role_name
            css = "selected" if is_sel else ""
            st.markdown(f"""
            <div class="role-card {css}">
                <div class="role-emoji">{role_info['emoji']}</div>
                <div class="role-name">{role_name}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Select", key=f"role_{role_name}", use_container_width=True):
                st.session_state.role_name = role_name
                st.rerun()

    selected_role = ROLES[st.session_state.role_name]
    st.markdown(f"""
    <div style="margin-top:12px;padding:10px 14px;background:rgba(124,58,237,0.08);
        border-radius:10px;border:1px solid rgba(124,58,237,0.2);">
        <span style="color:rgba(255,255,255,0.5);font-size:0.82rem;">Focus areas: </span>
        <span style="color:rgba(255,255,255,0.75);font-size:0.82rem;">{selected_role['focus']}</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns([1.2, 1], gap="large")

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### 📄 Resume (PDF)")
        resume_file = st.file_uploader("Upload resume", type=["pdf"], label_visibility="collapsed")
        if resume_file:
            st.success(f"✓  {resume_file.name}")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("##### 💼 Job Description *(optional)*")
        jd = st.text_area(
            "Job description",
            height=120,
            placeholder="Paste the job description for even more tailored questions (optional)...",
            label_visibility="collapsed"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### 🎭 Interviewer Persona")
        for name, info in PERSONAS.items():
            is_sel = st.session_state.persona == name
            border = "border:1.5px solid rgba(124,58,237,0.65);" if is_sel else "border:1px solid rgba(255,255,255,0.07);"
            bg = "background:rgba(124,58,237,0.1);" if is_sel else "background:rgba(255,255,255,0.02);"
            st.markdown(f"""
            <div style="{border}{bg}border-radius:11px;padding:12px 14px;margin-bottom:8px;">
                <div style="font-size:0.9rem;font-weight:600;color:#E2E8F0;">{info['emoji']} {name}</div>
                <div style="font-size:0.78rem;color:rgba(255,255,255,0.4);margin-top:3px;">{info['description']}</div>
            </div>""", unsafe_allow_html=True)
            if st.button(f"Select {name}", key=f"persona_{name}", use_container_width=True):
                st.session_state.persona = name
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        total_q = st.slider("Number of questions", 4, 10, MAX_QUESTIONS)
        st.session_state.total_questions = total_q
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        ready = bool(resume_file)
        start = st.button("🚀  Analyse Resume & Start", use_container_width=True,
                          disabled=not ready, type="primary")

    if not ready:
        st.markdown('<p style="text-align:center;color:rgba(255,255,255,0.28);font-size:0.8rem;margin-top:8px;">Upload your resume PDF to continue.</p>', unsafe_allow_html=True)

    if start and ready:
        with st.spinner("Reading your resume..."):
            try:
                resume_text = extract_text_from_pdf(resume_file)
                st.session_state.resume_text = resume_text
                st.session_state.optional_jd = jd or ""
                st.session_state.chat_history = []
                st.session_state.question_count = 0
                st.session_state.answer_ratings = []
                st.session_state.followup_asked = False
                st.session_state.evaluation = None
                st.session_state.gap_analysis = None
                st.session_state.session_saved = False
            except Exception as e:
                st.error(f"⚠️ **Error Reading PDF**: Could not extract text from the uploaded PDF. Please make sure it is not encrypted or corrupted. (Error: {e})")
                st.stop()

        with st.spinner("Checking your resume against the role..."):
            try:
                gap = analyze_resume_gaps(resume_text, st.session_state.role_name)
                st.session_state.gap_analysis = gap
                st.session_state.page = "gap_analysis"
                st.rerun()
            except Exception as e:
                show_api_error(e, "Checking resume gaps")

def page_gap_analysis():
    gap = st.session_state.gap_analysis
    role_name = st.session_state.role_name
    role = ROLES[role_name]

    st.markdown(f"""
    <div style="text-align:center;padding:20px 0 16px 0;">
        <div style="font-size:1.8rem;font-weight:700;color:#E2E8F0;">Resume Check — {role['emoji']} {role_name}</div>
        <div style="color:rgba(255,255,255,0.4);font-size:0.88rem;margin-top:6px;">
            Here's a quick look at your resume before the interview starts
        </div>
    </div>
    """, unsafe_allow_html=True)

    score = safe_int(gap.get("readiness_score", 5), 5)
    color = "#4ADE80" if score >= 7 else "#FBBF24" if score >= 5 else "#F87171"
    label = "Well Prepared" if score >= 7 else "Somewhat Prepared" if score >= 5 else "Needs More Prep"

    _, sc, _ = st.columns([1, 1, 1])
    with sc:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;padding:28px 20px;">
            <div style="font-size:3.5rem;font-weight:700;color:{color};line-height:1;">{score}/10</div>
            <div style="color:rgba(255,255,255,0.45);font-size:0.85rem;margin-top:6px;">Readiness Score</div>
            <div style="display:inline-block;margin-top:10px;padding:4px 14px;border-radius:20px;
                background:{color}22;border:1px solid {color}55;color:{color};font-size:0.82rem;font-weight:500;">
                {label}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### ✅ What your resume shows well")
        for s in gap.get("resume_strengths", []):
            st.markdown(f'<span class="tag-good">{s}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### 🔸 Gaps vs this role")
        for m in gap.get("missing_skills", []):
            st.markdown(f'<span class="tag-missing">{m}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    rec = gap.get("recommendation", "")
    if rec:
        st.markdown(f"""
        <div class="glass-card" style="border-left:3px solid #7C3AED;padding-left:20px;">
            <div style="color:rgba(255,255,255,0.45);font-size:0.78rem;margin-bottom:6px;">💡 COACH'S TIP BEFORE YOU START</div>
            <div style="color:#E2E8F0;font-size:0.93rem;line-height:1.6;">{rec}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        if st.button("🎤  Start Interview Now", use_container_width=True, type="primary"):
            with st.spinner("Your interviewer is warming up..."):
                try:
                    stage = get_current_stage(1, st.session_state.total_questions)
                    ctx = get_resume_context(st.session_state.resume_text)
                    first_msg = get_next_question(
                        chat_history=[],
                        resume_context=ctx,
                        optional_jd=st.session_state.optional_jd,
                        role_name=role_name,
                        persona_name=st.session_state.persona,
                        current_stage=stage,
                        question_number=1,
                        total_questions=st.session_state.total_questions
                    )
                    st.session_state.chat_history.append({"role": "assistant", "content": first_msg})
                    st.session_state.last_ai_question = first_msg
                    st.session_state.question_count = 1
                    st.session_state.page = "interview"
                    st.rerun()
                except Exception as e:
                    show_api_error(e, "Warming up interviewer")

def page_interview():
    total_q = st.session_state.total_questions
    current_q = st.session_state.question_count
    persona_name = st.session_state.persona
    persona = PERSONAS[persona_name]
    role_name = st.session_state.role_name

    h1, h2 = st.columns([4, 1])
    with h1:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
            <span style="font-size:1.4rem;">{persona['emoji']}</span>
            <div>
                <div style="font-weight:600;color:#E2E8F0;">{persona_name} · {ROLES[role_name]['emoji']} {role_name}</div>
                <div style="font-size:0.78rem;color:rgba(255,255,255,0.38);">Question {current_q} of {total_q}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with h2:
        if st.button("⏹  End Interview", type="secondary"):
            st.session_state.page = "evaluating"
            st.rerun()

    st.progress(min(current_q / total_q, 1.0))
    render_stage_bar(get_current_stage(current_q, total_q))

    render_chat()

    hint_col, _ = st.columns([2, 4])
    with hint_col:
        if st.button("💡  Get a hint", key="hint_btn"):
            last_q = next((m["content"] for m in reversed(st.session_state.chat_history) if m["role"] == "assistant"), "")
            with st.spinner("Thinking of a hint..."):
                try:
                    ctx = get_resume_context(st.session_state.resume_text)
                    hint = get_hint(last_q, ctx, role_name)
                    st.session_state.hint_text = hint
                    st.session_state.show_hint = True
                except Exception as e:
                    show_api_error(e, "Generating hint")

    if st.session_state.show_hint and st.session_state.hint_text:
        st.markdown(f"""
        <div style="background:rgba(251,191,36,0.07);border:1px solid rgba(251,191,36,0.2);
            border-radius:10px;padding:12px 16px;font-size:0.88rem;color:#FCD34D;margin:8px 0;">
            💡 <strong>Hint:</strong> {st.session_state.hint_text}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    with st.form("answer_form", clear_on_submit=True):
        user_input = st.text_area("Your answer", placeholder="Type your answer here...",
                                  height=100, label_visibility="collapsed")
        send_col, _ = st.columns([1, 3])
        with send_col:
            submitted = st.form_submit_button("Send →", use_container_width=True, type="primary")

    if submitted and user_input.strip():
        answer = user_input.strip()
        st.session_state.chat_history.append({"role": "user", "content": answer})
        st.session_state.show_hint = False
        st.session_state.hint_text = ""

        try:

            last_q = st.session_state.last_ai_question
            with st.spinner(""):
                rating = get_quick_rating(last_q, answer)

            rating_info = RATING_STYLES.get(rating, RATING_STYLES["Good"])
            st.session_state.answer_ratings.append({"rating": rating, **rating_info})

            weak = rating in ["Too Brief", "Needs Depth"]

            if weak and not st.session_state.followup_asked:

                with st.spinner("Interviewer is following up..."):
                    ctx = get_resume_context(st.session_state.resume_text)
                    followup = get_followup_question(last_q, answer, ctx, role_name, persona_name)
                st.session_state.chat_history.append({"role": "assistant", "content": followup})
                st.session_state.followup_asked = True

            else:

                if st.session_state.question_count >= total_q:
                    st.session_state.page = "evaluating"
                    st.rerun()

                next_num = st.session_state.question_count + 1
                next_stage = get_current_stage(next_num, total_q)

                with st.spinner("Interviewer is responding..."):
                    ctx = get_resume_context(st.session_state.resume_text)
                    ai_msg = get_next_question(
                        chat_history=st.session_state.chat_history,
                        resume_context=ctx,
                        optional_jd=st.session_state.optional_jd,
                        role_name=role_name,
                        persona_name=persona_name,
                        current_stage=next_stage,
                        question_number=next_num,
                        total_questions=total_q
                    )

                st.session_state.chat_history.append({"role": "assistant", "content": ai_msg})
                st.session_state.question_count = next_num
                st.session_state.last_ai_question = ai_msg
                st.session_state.followup_asked = False

            st.rerun()
        except Exception as e:
            st.session_state.chat_history.pop()
            show_api_error(e, "Responding to your answer")

def page_evaluating():
    st.markdown("""
    <div style="text-align:center;padding:80px 0;">
        <div style="font-size:2.8rem;margin-bottom:16px;">🧠</div>
        <div style="font-size:1.4rem;font-weight:600;color:#E2E8F0;margin-bottom:8px;">Analysing your performance...</div>
        <div style="color:rgba(255,255,255,0.38);font-size:0.88rem;">Going through every answer carefully.</div>
    </div>
    """, unsafe_allow_html=True)

    try:
        with st.spinner(""):
            ev = evaluate_interview(
                chat_history=st.session_state.chat_history,
                resume_text=st.session_state.resume_text,
                role_name=st.session_state.role_name,
                persona_name=st.session_state.persona
            )
            st.session_state.evaluation = ev

            save_session(
                role=st.session_state.role_name,
                persona=st.session_state.persona,
                evaluation=ev,
                question_count=st.session_state.question_count
            )
            st.session_state.session_saved = True
            st.session_state.page = "results"
        st.rerun()
    except Exception as e:
        show_api_error(e, "Evaluating your interview")
        st.markdown("<br>", unsafe_allow_html=True)
        _, center, _ = st.columns([1, 1, 1])
        with center:
            if st.button("🔄 Retry Evaluation", use_container_width=True):
                st.rerun()

def page_results():
    ev = st.session_state.evaluation
    if not ev:
        st.error("Evaluation data missing. Please restart.")
        return

    role_name = st.session_state.role_name
    persona_name = st.session_state.persona

    st.markdown(f"""
    <div style="text-align:center;padding:16px 0 10px 0;">
        <div style="font-size:1.8rem;font-weight:700;color:#E2E8F0;">Interview Complete 🎉</div>
        <div style="color:rgba(255,255,255,0.38);font-size:0.85rem;margin-top:4px;">
            {ROLES[role_name]['emoji']} {role_name} · {PERSONAS[persona_name]['emoji']} {persona_name}
        </div>
    </div>
    """, unsafe_allow_html=True)

    sc_col, chart_col = st.columns([1, 2], gap="large")

    with sc_col:
        overall = safe_int(ev.get("overall_score", 0))
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;padding:36px 20px;">
            <div class="score-big">{overall}</div>
            <div class="score-label">out of 100</div>
            <br>
            <p style="color:rgba(255,255,255,0.55);font-size:0.85rem;line-height:1.6;">
                {ev.get('summary', '')}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with chart_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### Skills Breakdown")
        st.plotly_chart(build_radar_chart(ev), use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### ✅ Strengths")
        for s in ev.get("top_strengths", []):
            st.markdown(f'<span class="tag-good">{s}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("##### 🎯 Work On These")
        for a in ev.get("areas_to_improve", []):
            st.markdown(f'<span class="tag-improve">{a}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📋 Question-by-Question Feedback")

    for i, qf in enumerate(ev.get("question_feedbacks", []), 1):
        score = safe_int(qf.get("score", 0))
        color = "#4ADE80" if score >= 7 else "#FBBF24" if score >= 5 else "#F87171"
        with st.expander(f"Q{i}  ·  Score: {score}/10  ·  {qf.get('question','')[:75]}..."):
            a_col, b_col = st.columns(2, gap="medium")
            with a_col:
                st.markdown("**Your Answer**")
                st.markdown(f'<div class="glass-card" style="font-size:0.86rem;color:rgba(255,255,255,0.65);">{qf.get("candidate_answer","")}</div>', unsafe_allow_html=True)
                st.markdown("**What Worked ✅**")
                st.markdown(f'<div class="glass-card" style="font-size:0.86rem;color:#4ADE80;">{qf.get("what_was_good","")}</div>', unsafe_allow_html=True)
            with b_col:
                st.markdown("**What to Improve 🎯**")
                st.markdown(f'<div class="glass-card" style="font-size:0.86rem;color:#FCD34D;">{qf.get("what_to_improve","")}</div>', unsafe_allow_html=True)
                st.markdown("**Ideal Approach 💡**")
                st.markdown(f'<div class="glass-card" style="font-size:0.86rem;color:#93C5FD;">{qf.get("ideal_answer_hint","")}</div>', unsafe_allow_html=True)

    sessions = load_all_sessions()
    if sessions:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📅 Your Past Sessions")
        for s in sessions:
            score = safe_int(s.get("overall_score", 0))
            color = "#4ADE80" if score >= 70 else "#FBBF24" if score >= 50 else "#F87171"
            role_emoji = ROLES.get(s.get("role", ""), {}).get("emoji", "🎯")
            persona_emoji = PERSONAS.get(s.get("persona", ""), {}).get("emoji", "🤖")
            st.markdown(f"""
            <div class="session-row">
                <div class="session-score" style="color:{color};">{score}</div>
                <div style="flex:1;">
                    <div style="font-size:0.88rem;font-weight:600;color:#E2E8F0;">{role_emoji} {s.get('role','?')} · {persona_emoji} {s.get('persona','?')}</div>
                    <div style="font-size:0.76rem;color:rgba(255,255,255,0.35);">{s.get('date','')} · {s.get('questions_answered',0)} questions</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    b1, b2, b3 = st.columns(3, gap="medium")

    with b1:
        try:
            pdf_bytes = generate_pdf(ev, role_name, persona_name)
            st.download_button("⬇️  Download PDF Report", data=pdf_bytes,
                               file_name="interview_report.pdf", mime="application/pdf",
                               use_container_width=True)
        except Exception as e:
            st.error(f"⚠️ PDF report generation failed. ({e})")
    with b2:
        if st.button("🔄  Try Again", use_container_width=True):
            for key in ["chat_history", "question_count", "evaluation", "answer_ratings",
                        "followup_asked", "hint_text", "show_hint", "gap_analysis", "session_saved"]:
                st.session_state[key] = [] if key in ["chat_history", "answer_ratings"] else \
                                        0 if key == "question_count" else \
                                        False if key in ["followup_asked", "show_hint", "session_saved"] else \
                                        None if key in ["evaluation", "gap_analysis"] else ""
            st.session_state.page = "setup"
            st.rerun()

    with b3:
        if st.button("🏠  New Interview", use_container_width=True, type="secondary"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

page = st.session_state.page

if page == "setup":
    page_setup()
elif page == "gap_analysis":
    page_gap_analysis()
elif page == "interview":
    page_interview()
elif page == "evaluating":
    page_evaluating()
elif page == "results":
    page_results()
