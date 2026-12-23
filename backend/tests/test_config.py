from app.core.config import Settings


def test_default_settings() -> None:
    settings = Settings(_env_file=None)
    assert settings.llm_provider == "ollama"
    assert settings.ollama_model == "llama3:latest"
    assert settings.ollama_num_ctx == 8192
    assert settings.cors_origin_list() == ["http://localhost:4200"]


def test_cors_origin_list_splits_and_strips() -> None:
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:4200, https://example.com ",
    )
    assert settings.cors_origin_list() == [
        "http://localhost:4200",
        "https://example.com",
    ]
