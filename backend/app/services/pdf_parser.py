from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.core.config import get_settings
from app.core.errors import AppError

_settings = get_settings()
MAX_FILE_BYTES = _settings.max_file_bytes
MAX_PDF_PAGES = _settings.max_pdf_pages
PDF_MAGIC_BYTES = b"%PDF-"


def extract_text_from_pdf(data: bytes, filename: str | None = None) -> str:
    """Validate PDF bytes and return extracted text without storing the file."""
    if filename and not filename.lower().endswith(".pdf"):
        raise AppError(
            400,
            "invalid_file_type",
            "Only PDF files are supported. Please upload a .pdf file or paste your resume text.",
        )

    if len(data) == 0:
        raise AppError(400, "empty_file", "The uploaded PDF file is empty.")

    if len(data) > MAX_FILE_BYTES:
        raise AppError(
            413,
            "file_too_large",
            "The uploaded PDF exceeds the 5 MB size limit.",
        )

    # Check magic bytes so renamed non-PDF files ("fake .pdf") are rejected immediately.
    if not data.startswith(PDF_MAGIC_BYTES):
        raise AppError(
            400,
            "invalid_pdf",
            "The uploaded file is not a valid PDF document.",
        )

    try:
        reader = PdfReader(BytesIO(data))
    except PdfReadError as exc:
        raise AppError(
            400,
            "invalid_pdf",
            "Could not read the uploaded PDF. It may be corrupted.",
        ) from exc

    if reader.is_encrypted:
        raise AppError(
            400,
            "encrypted_pdf",
            "Password-protected PDFs are not supported. Please unlock it or paste your text.",
        )

    if len(reader.pages) > MAX_PDF_PAGES:
        raise AppError(
            400,
            "too_many_pages",
            f"The PDF has {len(reader.pages)} pages. "
            f"Please upload a resume with {MAX_PDF_PAGES} pages or fewer.",
        )

    page_texts: list[str] = []
    for page in reader.pages:
        page_texts.append(page.extract_text() or "")

    combined_text = "\n".join(page_texts).strip()
    if not combined_text:
        raise AppError(
            400,
            "scanned_pdf_no_text",
            "No readable text was found in this PDF. "
            "It may be scanned or image-only; please paste your resume text instead.",
        )

    return combined_text
