"""
resume_parser.py - Pull plain text out of a resume PDF using pdfplumber.

pdfplumber reads the text layer of each page. A scanned resume is just an
image with no text layer, so we detect that and raise a friendly error
instead of silently returning nothing.
"""
import pdfplumber

# If a PDF gives us fewer characters than this, it is almost certainly a scan.
MIN_TEXT_LENGTH = 30


class ResumeParseError(Exception):
    """Raised with a message that is safe to show directly to the user."""


def extract_text(pdf_path):
    """Return all text from the PDF at `pdf_path` as one string."""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            if len(pdf.pages) == 0:
                raise ResumeParseError("This PDF has no pages.")
            # extract_text() returns None for pages without text, hence `or ""`.
            pages = [page.extract_text() or "" for page in pdf.pages]
    except ResumeParseError:
        raise
    except Exception:
        # Corrupted file, password-protected, or not really a PDF.
        raise ResumeParseError(
            "We couldn't read this PDF. Please make sure it isn't corrupted "
            "or password-protected, and try again.")

    text = "\n".join(pages).strip()
    if len(text) < MIN_TEXT_LENGTH:
        raise ResumeParseError(
            "We couldn't find any text in this PDF. It may be a scanned image. "
            "Please upload a resume exported as a text-based PDF (e.g. from Word or Google Docs).")
    return text
