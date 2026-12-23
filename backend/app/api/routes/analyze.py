from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.core.rate_limit import check_rate_limit
from app.schemas.analysis import ResumeAnalysis
from app.services.analyzer import run_analysis
from app.services.pdf_parser import MAX_FILE_BYTES, extract_text_from_pdf

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post(
    "/analyze",
    response_model=ResumeAnalysis,
    dependencies=[Depends(check_rate_limit)],
)
async def analyze_resume(
    file: UploadFile | None = File(default=None),
    resume_text: str | None = Form(default=None),
    job_description: str | None = Form(default=None),
    settings: Settings = Depends(get_settings),
) -> ResumeAnalysis:
    """Analyze a PDF resume or pasted text with an optional job description."""
    source_text = ""

    if file is not None and file.filename:
        data = await file.read(MAX_FILE_BYTES + 1)
        source_text = extract_text_from_pdf(data, filename=file.filename)
    elif resume_text is not None:
        source_text = resume_text
    else:
        raise AppError(
            400,
            "empty_input",
            "Please upload a PDF resume or paste your resume text.",
        )

    return run_analysis(source_text, job_description, settings)
