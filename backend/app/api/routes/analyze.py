import json
from collections.abc import Iterator

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import StreamingResponse

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.core.rate_limit import check_rate_limit
from app.schemas.analysis import ResumeAnalysis
from app.services.analyzer import run_analysis
from app.services.pdf_parser import MAX_FILE_BYTES, extract_text_from_pdf

router = APIRouter(prefix="/api", tags=["analysis"])


def _sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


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


@router.post(
    "/analyze/stream",
    dependencies=[Depends(check_rate_limit)],
)
async def analyze_resume_stream(
    file: UploadFile | None = File(default=None),
    resume_text: str | None = Form(default=None),
    job_description: str | None = Form(default=None),
    settings: Settings = Depends(get_settings),
) -> StreamingResponse:
    """Stream real analysis progress stages as Server-Sent Events (SSE)."""
    raw_file_bytes: bytes | None = None
    filename: str | None = None
    if file is not None and file.filename:
        filename = file.filename
        raw_file_bytes = await file.read(MAX_FILE_BYTES + 1)

    def event_stream() -> Iterator[str]:
        try:
            yield _sse_event(
                {"stage": "reading_file", "status": "active", "message": "Reading resume input."}
            )
            if raw_file_bytes is not None and filename:
                source_text = extract_text_from_pdf(raw_file_bytes, filename=filename)
            elif resume_text is not None:
                source_text = resume_text
            else:
                raise AppError(
                    400,
                    "empty_input",
                    "Please upload a PDF resume or paste your resume text.",
                )
            yield _sse_event(
                {"stage": "reading_file", "status": "done", "message": "Resume input ready."}
            )

            yield _sse_event(
                {
                    "stage": "extracting_skills",
                    "status": "active",
                    "message": "Extracting skills and evidence lines.",
                }
            )
            yield _sse_event(
                {
                    "stage": "reading_job",
                    "status": "active",
                    "message": "Parsing job description requirements.",
                }
            )
            result = run_analysis(source_text, job_description, settings)
            yield _sse_event(
                {"stage": "extracting_skills", "status": "done", "message": "Skills extracted."}
            )
            yield _sse_event(
                {"stage": "reading_job", "status": "done", "message": "Job description parsed."}
            )

            yield _sse_event(
                {"stage": "matching", "status": "active", "message": "Matching requirements."}
            )
            yield _sse_event(
                {"stage": "matching", "status": "done", "message": "Requirements matched."}
            )

            yield _sse_event(
                {"stage": "writing_report", "status": "active", "message": "Formatting report."}
            )
            yield _sse_event(
                {"stage": "writing_report", "status": "done", "message": "Report ready."}
            )
            yield _sse_event({"stage": "complete", "result": result.model_dump()})
        except AppError as exc:
            yield _sse_event({"stage": "error", "code": exc.code, "message": exc.message})
        except Exception:
            yield _sse_event(
                {
                    "stage": "error",
                    "code": "analysis_failed",
                    "message": "Unable to complete analysis. Please try again.",
                }
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
