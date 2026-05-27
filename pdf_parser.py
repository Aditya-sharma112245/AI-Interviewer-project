from pypdf import PdfReader

def extract_text_from_pdf(uploaded_file) -> str:
    """Extract all text from a PDF resume."""
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()

def get_resume_context(resume_text: str, max_chars: int = 4000) -> str:
    """Return the resume text trimmed to a safe context length."""
    return resume_text[:max_chars]
