from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from config import MISTRAL_API_KEY, MISTRAL_MODEL, PERSONAS, ROLES, INTERVIEW_STAGES
import time
import functools
import logging

logger = logging.getLogger(__name__)

def retry_on_rate_limit(max_retries=5, initial_backoff=2):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            backoff = initial_backoff
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    err_msg = str(e).lower()
                    is_transient = any(
                        val in err_msg 
                        for val in ["429", "rate limit", "rate_limited", "status code 429", "too many requests", "500", "502", "503", "504"]
                    )
                    if is_transient and attempt < max_retries - 1:
                        logger.warning(
                            f"Transient API error encountered in {func.__name__} (attempt {attempt + 1}/{max_retries}). "
                            f"Retrying in {backoff} seconds... Error: {e}"
                        )
                        time.sleep(backoff)
                        backoff *= 2
                        continue
                    else:
                        raise e
        return wrapper
    return decorator

def get_llm(temperature: float = 0.7) -> ChatMistralAI:
    return ChatMistralAI(
        model=MISTRAL_MODEL,
        api_key=MISTRAL_API_KEY,
        temperature=temperature
    )

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def analyze_resume_gaps(resume_text: str, role_name: str) -> dict:
    """
    Pre-interview check: compare resume against the target role
    and return a quick readiness report.
    """
    role = ROLES[role_name]
    llm = get_llm(temperature=0.2)
    parser = JsonOutputParser()

    format_instructions = """Return JSON with exactly this structure:
{
  "readiness_score": <integer 1-10>,
  "resume_strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "missing_skills": ["<missing skill 1>", "<missing skill 2>", "<missing skill 3>"],
  "recommendation": "<1-2 sentence tip for the candidate before the interview starts>"
}"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a career coach doing a quick pre-interview resume check.
Be honest, specific, and constructive. Compare what the resume shows vs what the role needs.

{format_instructions}

Return ONLY valid JSON. No markdown, no extra text."""),
        ("human", """Target Role: {role_name}
Role Focus: {role_focus}
Key Skills Required: {key_skills}

Candidate Resume:
{resume_text}

Give an honest, brief gap analysis.""")
    ])

    chain = prompt | llm | parser
    return chain.invoke({
        "role_name": role_name,
        "role_focus": role["focus"],
        "key_skills": ", ".join(role["key_skills"]),
        "resume_text": resume_text[:4000],
        "format_instructions": format_instructions
    })

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def get_quick_rating(question: str, answer: str) -> str:
    """
    Fast one-call rating of a candidate's answer.
    Returns exactly one of: Strong / Good / Needs Depth / Too Brief
    """
    llm = get_llm(temperature=0.1)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """Rate this interview answer using ONE of these four labels:
- "Strong" — detailed, specific, well-structured
- "Good" — decent but lacks some depth or specifics
- "Needs Depth" — on the right track but too vague or generic
- "Too Brief" — too short or barely addresses the question

Reply with ONLY the label. Nothing else."""),
        ("human", "Question: {question}\n\nAnswer: {answer}")
    ])

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({"question": question, "answer": answer}).strip()

    for valid in ["Strong", "Good", "Needs Depth", "Too Brief"]:
        if valid.lower() in result.lower():
            return valid
    return "Good"

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def get_followup_question(
    original_question: str,
    weak_answer: str,
    resume_context: str,
    role_name: str,
    persona_name: str
) -> str:
    """
    When a candidate's answer is weak or too brief,
    generate a targeted follow-up that drills deeper.
    """
    persona = PERSONAS[persona_name]
    llm = get_llm(temperature=0.65)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an interviewer. The candidate gave a weak or vague answer to your question.
Your persona: {persona_style}

Ask ONE targeted follow-up question that pushes them to be more specific or give a concrete example.
Do NOT repeat the original question. Dig one level deeper.
Keep it short — one sentence only."""),
        ("human", """Original question: {original_question}
Candidate's answer: {weak_answer}
Resume context: {resume_context}
Role: {role_name}

Ask your follow-up now.""")
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "persona_style": persona["style"],
        "original_question": original_question,
        "weak_answer": weak_answer,
        "resume_context": resume_context,
        "role_name": role_name
    })

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def get_next_question(
    chat_history: list,
    resume_context: str,
    optional_jd: str,
    role_name: str,
    persona_name: str,
    current_stage: str,
    question_number: int,
    total_questions: int
) -> str:
    persona = PERSONAS[persona_name]
    role = ROLES[role_name]
    llm = get_llm(temperature=0.75)

    history_text = ""
    for msg in chat_history:
        label = "Interviewer" if msg["role"] == "assistant" else "Candidate"
        history_text += f"{label}: {msg['content']}\n\n"

    jd_block = f"\nJob Description:\n{optional_jd.strip()}" if optional_jd and optional_jd.strip() else ""

    system_prompt = f"""You are an AI interviewer hiring for: {role_name}
Persona: {persona_name} — {persona['style']}
Role focus: {role['focus']}
Current stage: {current_stage}
This is main question {question_number} of {total_questions}.

RULES:
- Ask exactly ONE question. Never ask two at once.
- Be concise and natural — like a real human interviewer.
- Briefly react to the candidate's last answer, then ask the next question.
- If this is the first message, introduce yourself briefly and jump into the first question.
- Introduction: warm opener, ask them to introduce themselves.
- Resume Deep Dive: ask about a specific project or experience from their resume.
- Technical Round: ask a technical question relevant to {role_name}.
- Behavioral Round: ask a situational question, expect STAR-format. Relate to: {role['behavioral_focus']}.
- Wrap-up: ask if they have questions, then close gracefully.
- Stay in character at all times."""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", """{jd_block}
Relevant resume context:
{resume_context}

Conversation so far:
{history}

Respond as the interviewer now.""")
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "resume_context": resume_context,
        "jd_block": jd_block,
        "history": history_text if history_text else "(Interview just started)"
    })

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def get_hint(question: str, resume_context: str, role_name: str) -> str:
    llm = get_llm(temperature=0.4)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a career coach. Give a SHORT practical hint (2-3 sentences) to help
the candidate answer this interview question well.
Be specific to their background. Don't give away the full answer."""),
        ("human", """Role: {role_name}
Question: {question}
Resume context: {resume_context}

Give a quick, useful hint.""")
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "question": question,
        "resume_context": resume_context,
        "role_name": role_name
    })

def get_current_stage(question_number: int, total_questions: int) -> str:
    if question_number == 1:
        return INTERVIEW_STAGES[0]
    elif question_number == total_questions:
        return INTERVIEW_STAGES[4]
    else:

        middle = total_questions - 2
        pos = question_number - 2
        progress = pos / max(middle - 1, 1)
        if progress < 0.33:
            return INTERVIEW_STAGES[1]
        elif progress < 0.67:
            return INTERVIEW_STAGES[2]
        else:
            return INTERVIEW_STAGES[3]

