from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from config import MISTRAL_API_KEY, MISTRAL_MODEL, ROLES
from interviewer import retry_on_rate_limit

@retry_on_rate_limit(max_retries=5, initial_backoff=2)
def evaluate_interview(
    chat_history: list,
    resume_text: str,
    role_name: str,
    persona_name: str
) -> dict:
    role = ROLES.get(role_name, {})

    llm = ChatMistralAI(
        model=MISTRAL_MODEL,
        api_key=MISTRAL_API_KEY,
        temperature=0.2
    )
    parser = JsonOutputParser()

    pairs = []
    current_q = None
    for msg in chat_history:
        if msg["role"] == "assistant":
            current_q = msg["content"]
        elif msg["role"] == "user" and current_q:
            pairs.append({"question": current_q, "answer": msg["content"]})
            current_q = None

    if not pairs:
        return {
            "overall_score": 0,
            "technical_score": 0,
            "communication_score": 0,
            "problem_solving_score": 0,
            "job_alignment_score": 0,
            "behavioral_score": 0,
            "summary": "The interview was ended before any questions were answered. No evaluation can be performed.",
            "top_strengths": ["No answers submitted"],
            "areas_to_improve": ["Please complete the interview questions to receive feedback."],
            "question_feedbacks": []
        }

    transcript = ""
    for i, pair in enumerate(pairs, 1):
        transcript += f"Q{i}: {pair['question']}\nCandidate: {pair['answer']}\n\n"

    format_instructions = """Return JSON with exactly this structure (no markdown, no extra text):
{
  "overall_score": <integer 0-100>,
  "technical_score": <integer 0-10>,
  "communication_score": <integer 0-10>,
  "problem_solving_score": <integer 0-10>,
  "job_alignment_score": <integer 0-10>,
  "behavioral_score": <integer 0-10>,
  "summary": "<2-3 sentence honest summary of overall performance>",
  "top_strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "areas_to_improve": ["<area 1>", "<area 2>", "<area 3>"],
  "question_feedbacks": [
    {
      "question": "<the interview question asked>",
      "candidate_answer": "<brief summary of what candidate said>",
      "score": <integer 0-10>,
      "what_was_good": "<what worked well in the answer>",
      "what_to_improve": "<what was missing or weak>",
      "ideal_answer_hint": "<brief example of what a strong answer looks like>"
    }
  ]
}"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert interviewer evaluating a candidate for a {role_name} role.
Key skills to assess: {key_skills}

Be fair, honest, and constructive. Recognise good answers and flag weak ones clearly.

RULES FOR EVALUATION:
- Evaluate ONLY the questions that are explicitly present in the "Interview Transcript".
- Do NOT invent, assume, or hallucinate any questions that are not listed in the transcript.
- The length of the "question_feedbacks" array in the JSON must EXACTLY match the number of questions in the transcript.
- If the candidate skipped or left the interview early, you MUST penalize the overall_score and all dimension scores heavily to reflect the incomplete attempt.

{format_instructions}

Return ONLY valid JSON."""),
        ("human", """Candidate Resume:
{resume_text}

Interview Transcript:
{transcript}

Interviewer Persona Used: {persona_name}

Evaluate and return the JSON.""")
    ])

    chain = prompt | llm | parser
    return chain.invoke({
        "role_name": role_name,
        "key_skills": ", ".join(role.get("key_skills", [])),
        "resume_text": resume_text[:4000],
        "transcript": transcript,
        "persona_name": persona_name,
        "format_instructions": format_instructions
    })
