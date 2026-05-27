import os
from dotenv import load_dotenv

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL = "mistral-large-latest"

MAX_QUESTIONS = 6
CHROMA_DIR = "./chroma_store"
SESSIONS_DIR = "./sessions"

PERSONAS = {
    "Encouraging Coach": {
        "emoji": "🤝",
        "description": "Supportive and educational. Guides you through answers.",
        "style": "You are warm, encouraging, and patient. You celebrate good answers and gently correct mistakes with brief explanations. Make the candidate feel comfortable while still being thorough."
    },
    "Hardcore Tech Lead": {
        "emoji": "💻",
        "description": "No fluff. Expects depth, precision, real-world reasoning.",
        "style": "You are direct, technical, and unimpressed by vague answers. You push back when the candidate is not specific enough. You expect real-world depth and concrete examples."
    },
    "FAANG Recruiter": {
        "emoji": "🚀",
        "description": "Structured. STAR method, scale, measurable impact.",
        "style": "You are professional and structured. You expect STAR-format answers for behavioral questions. You always probe for measurable impact, scale, and data-driven thinking."
    }
}

ROLES = {
    "Backend Engineer": {
        "emoji": "⚙️",
        "focus": "REST APIs, databases, system design, scalability, caching, microservices",
        "key_skills": ["REST APIs", "databases", "system design", "caching", "data structures", "algorithms"],
        "behavioral_focus": "handling production incidents, collaborating on large codebases, owning services"
    },
    "Frontend Developer": {
        "emoji": "🎨",
        "focus": "JavaScript, React/Vue, CSS, performance, accessibility, UI/UX",
        "key_skills": ["JavaScript", "React", "CSS", "web performance", "accessibility", "responsive design"],
        "behavioral_focus": "collaborating with designers, handling cross-browser issues, shipping fast"
    },
    "Full Stack Developer": {
        "emoji": "🔄",
        "focus": "End-to-end development, APIs, React, databases, deployment",
        "key_skills": ["JavaScript", "Node.js", "React", "SQL/NoSQL", "REST APIs", "deployment"],
        "behavioral_focus": "owning features end-to-end, balancing frontend and backend priorities"
    },
    "Data Scientist": {
        "emoji": "📊",
        "focus": "ML models, statistics, EDA, Python, feature engineering, model evaluation",
        "key_skills": ["Python", "pandas", "scikit-learn", "statistics", "SQL", "data visualization"],
        "behavioral_focus": "communicating findings to non-technical stakeholders, hypothesis-driven thinking"
    },
    "Machine Learning Engineer": {
        "emoji": "🤖",
        "focus": "ML pipelines, model deployment, MLOps, deep learning, optimisation",
        "key_skills": ["Python", "PyTorch/TensorFlow", "MLOps", "model serving", "distributed training"],
        "behavioral_focus": "moving models from research to production, working with research scientists"
    },
    "DevOps Engineer": {
        "emoji": "🛠️",
        "focus": "CI/CD, Docker, Kubernetes, cloud (AWS/GCP/Azure), monitoring, IaC",
        "key_skills": ["Docker", "Kubernetes", "CI/CD pipelines", "cloud platforms", "Linux", "Terraform"],
        "behavioral_focus": "handling on-call incidents, reducing deployment risk, improving reliability"
    },
    "Data Analyst": {
        "emoji": "📈",
        "focus": "SQL, dashboards, business intelligence, storytelling with data",
        "key_skills": ["SQL", "Excel", "Tableau/Power BI", "Python basics", "statistics", "reporting"],
        "behavioral_focus": "presenting insights to stakeholders, turning numbers into decisions"
    },
    "Android Developer": {
        "emoji": "📱",
        "focus": "Kotlin/Java, Android SDK, Jetpack Compose, performance, testing",
        "key_skills": ["Kotlin", "Android SDK", "Jetpack Compose", "REST APIs", "unit testing", "performance"],
        "behavioral_focus": "handling app store reviews, releasing stable updates, user feedback cycles"
    },
    "Product Manager": {
        "emoji": "📋",
        "focus": "Product strategy, user research, roadmaps, metrics, prioritisation",
        "key_skills": ["product strategy", "user research", "A/B testing", "KPIs/OKRs", "roadmap planning"],
        "behavioral_focus": "prioritising under constraints, managing competing stakeholder demands"
    },
    "Cybersecurity Analyst": {
        "emoji": "🔒",
        "focus": "Threat analysis, penetration testing, SIEM, compliance, incident response",
        "key_skills": ["threat modelling", "network security", "SIEM tools", "compliance frameworks", "pen testing"],
        "behavioral_focus": "responding to live incidents, communicating risk to non-technical leadership"
    }
}

INTERVIEW_STAGES = [
    "Introduction",
    "Resume Deep Dive",
    "Technical Round",
    "Behavioral Round",
    "Wrap-up"
]

RATING_STYLES = {
    "Strong":      {"color": "#4ADE80", "bg": "rgba(74,222,128,0.12)",  "border": "rgba(74,222,128,0.3)",  "icon": "✅"},
    "Good":        {"color": "#60A5FA", "bg": "rgba(96,165,250,0.12)",  "border": "rgba(96,165,250,0.3)",  "icon": "👍"},
    "Needs Depth": {"color": "#FBBF24", "bg": "rgba(251,191,36,0.12)", "border": "rgba(251,191,36,0.3)", "icon": "🔸"},
    "Too Brief":   {"color": "#F87171", "bg": "rgba(248,113,113,0.12)","border": "rgba(248,113,113,0.3)","icon": "⚠️"},
}
