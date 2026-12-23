from langchain_core.runnables import Runnable
from langchain_ollama import ChatOllama

from app.core.config import Settings
from app.llm.prompts import build_analysis_prompt, format_prompt_inputs
from app.schemas.analysis import ResumeAnalysis


def create_ollama_chain(settings: Settings) -> Runnable:
    """Create a prompt -> ChatOllama structured output runnable."""
    llm = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        num_ctx=settings.ollama_num_ctx,
        temperature=0,
    )
    structured_llm = llm.with_structured_output(
        ResumeAnalysis,
        method="json_schema",
    )
    return build_analysis_prompt() | structured_llm


def analyze_with_ollama(
    resume_text: str,
    job_description: str | None,
    settings: Settings,
) -> ResumeAnalysis:
    chain = create_ollama_chain(settings)
    inputs = format_prompt_inputs(resume_text, job_description)
    result = chain.invoke(inputs)
    if isinstance(result, ResumeAnalysis):
        return result
    return ResumeAnalysis.model_validate(result)
