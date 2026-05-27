import json
import os
from datetime import datetime
from config import SESSIONS_DIR

def _ensure_dir():
    os.makedirs(SESSIONS_DIR, exist_ok=True)

def save_session(role: str, persona: str, evaluation: dict, question_count: int) -> str:
    _ensure_dir()
    session = {
        "date": datetime.now().strftime("%d %b %Y, %H:%M"),
        "role": role,
        "persona": persona,
        "overall_score": evaluation.get("overall_score", 0),
        "technical_score": evaluation.get("technical_score", 0),
        "communication_score": evaluation.get("communication_score", 0),
        "problem_solving_score": evaluation.get("problem_solving_score", 0),
        "questions_answered": question_count,
        "summary": evaluation.get("summary", ""),
        "top_strengths": evaluation.get("top_strengths", []),
        "areas_to_improve": evaluation.get("areas_to_improve", [])
    }
    filename = datetime.now().strftime("session_%Y%m%d_%H%M%S.json")
    filepath = os.path.join(SESSIONS_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(session, f, indent=2)
    return filepath

def load_all_sessions() -> list:
    _ensure_dir()
    sessions = []
    for fname in sorted(os.listdir(SESSIONS_DIR), reverse=True):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(SESSIONS_DIR, fname), encoding="utf-8") as f:
                    sessions.append(json.load(f))
            except Exception:
                pass
    return sessions[:10]
