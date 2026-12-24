from langchain_core.runnables import Runnable
from langchain_groq import ChatGroq

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.prompts import build_analysis_prompt, format_prompt_inputs
from app.schemas.analysis import ResumeAnalysis


def create_groq_chain(settings: Settings) -> Runnable:
    """Create a prompt -> ChatGroq structured output runnable with strict JSON schema."""
    if not settings.groq_api_key.strip():
        raise AppError(
            503,
            "missing_api_key",
            "GROQ_API_KEY is not configured on the server.",
        )

    llm = ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
        timeout=30,
        max_tokens=4096,
    )
    structured_llm = llm.with_structured_output(
        ResumeAnalysis,
        method="function_calling",
        strict=True,
    )
    return build_analysis_prompt() | structured_llm


def analyze_with_groq(
    resume_text: str,
    job_description: str | None,
    settings: Settings,
) -> ResumeAnalysis:
    chain = create_groq_chain(settings)
    inputs = format_prompt_inputs(resume_text, job_description)
    result = chain.invoke(inputs)
    if isinstance(result, ResumeAnalysis):
        return result
    return ResumeAnalysis.model_validate(result)
