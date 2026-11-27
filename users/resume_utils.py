
from pathlib import Path
import pdfplumber
from docx import Document


def extract_resume_text(file_path):

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":

        text_parts = []

        with pdfplumber.open(file_path) as pdf:

            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")

        return "\n".join(text_parts)

    elif extension == ".docx":

        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        return "\n".join(paragraphs)

    return ""
