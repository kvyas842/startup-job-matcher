"""
Tests for resume_parser.py.  We build tiny PDFs in memory so no fixture
files are needed. Run all tests with:  pytest
"""
import pytest

from matcher.resume_parser import ResumeParseError, extract_text


def write_pdf(path, text):
    """Write a minimal one-page PDF containing `text` (or no text if empty)."""
    stream = ("BT /F1 12 Tf 72 720 Td (%s) Tj ET" % text) if text else ""
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        "<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = "%PDF-1.4\n"
    offsets = []
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += "%d 0 obj\n%s\nendobj\n" % (i, obj)
    xref = len(out)
    out += "xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += "".join("%010d 00000 n \n" % o for o in offsets)
    out += "trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    path.write_bytes(out.encode("latin-1"))


def test_extracts_text(tmp_path):
    pdf = tmp_path / "resume.pdf"
    write_pdf(pdf, "Jane Doe - Skills: Python, SQL, Flask and Git")
    assert "Python, SQL, Flask" in extract_text(str(pdf))


def test_empty_pdf_gives_friendly_error(tmp_path):
    pdf = tmp_path / "scan.pdf"
    write_pdf(pdf, "")
    with pytest.raises(ResumeParseError, match="scanned"):
        extract_text(str(pdf))


def test_not_a_pdf_gives_friendly_error(tmp_path):
    fake = tmp_path / "fake.pdf"
    fake.write_text("this is not a pdf")
    with pytest.raises(ResumeParseError):
        extract_text(str(fake))
