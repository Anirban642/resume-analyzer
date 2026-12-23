from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

from app.core.errors import AppError
from app.services.pdf_parser import MAX_FILE_BYTES, MAX_PDF_PAGES, extract_text_from_pdf


def test_rejects_wrong_file_extension() -> None:
    with pytest.raises(AppError) as exc_info:
        extract_text_from_pdf(b"%PDF-1.4 content", filename="resume.docx")
    assert exc_info.value.code == "invalid_file_type"


def test_rejects_empty_file() -> None:
    with pytest.raises(AppError) as exc_info:
        extract_text_from_pdf(b"", filename="resume.pdf")
    assert exc_info.value.code == "empty_file"


def test_rejects_oversized_file() -> None:
    oversized = b"%PDF-" + (b"0" * MAX_FILE_BYTES)
    with pytest.raises(AppError) as exc_info:
        extract_text_from_pdf(oversized, filename="big.pdf")
    assert exc_info.value.status_code == 413
    assert exc_info.value.code == "file_too_large"


def test_rejects_fake_pdf() -> None:
    with pytest.raises(AppError) as exc_info:
        extract_text_from_pdf(b"not really a pdf", filename="resume.pdf")
    assert exc_info.value.code == "invalid_pdf"


def test_rejects_encrypted_pdf() -> None:
    mock_reader = MagicMock()
    mock_reader.is_encrypted = True
    with patch("app.services.pdf_parser.PdfReader", return_value=mock_reader):
        with pytest.raises(AppError) as exc_info:
            extract_text_from_pdf(b"%PDF-1.4 fake", filename="locked.pdf")
    assert exc_info.value.code == "encrypted_pdf"


def test_rejects_too_many_pages() -> None:
    mock_reader = MagicMock()
    mock_reader.is_encrypted = False
    mock_reader.pages = [MagicMock() for _ in range(MAX_PDF_PAGES + 1)]
    with patch("app.services.pdf_parser.PdfReader", return_value=mock_reader):
        with pytest.raises(AppError) as exc_info:
            extract_text_from_pdf(b"%PDF-1.4 fake", filename="long.pdf")
    assert exc_info.value.code == "too_many_pages"


def test_rejects_scanned_pdf_without_text() -> None:
    page = MagicMock()
    page.extract_text.return_value = "   \n  "
    mock_reader = MagicMock()
    mock_reader.is_encrypted = False
    mock_reader.pages = [page]
    with patch("app.services.pdf_parser.PdfReader", return_value=mock_reader):
        with pytest.raises(AppError) as exc_info:
            extract_text_from_pdf(b"%PDF-1.4 fake", filename="scan.pdf")
    assert exc_info.value.code == "scanned_pdf_no_text"


def test_extracts_text_from_valid_pdf() -> None:
    page = MagicMock()
    page.extract_text.return_value = "Anirban Das - Software Engineer"
    mock_reader = MagicMock()
    mock_reader.is_encrypted = False
    mock_reader.pages = [page]
    with patch("app.services.pdf_parser.PdfReader", return_value=mock_reader):
        result = extract_text_from_pdf(b"%PDF-1.4 fake", filename="resume.pdf")
    assert result == "Anirban Das - Software Engineer"
