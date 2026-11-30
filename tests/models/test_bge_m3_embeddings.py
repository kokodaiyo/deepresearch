from __future__ import annotations

from deepresearch_agent.models import get_models


class _FakeOpenAIEmbeddings:
    def __init__(self, **config):
        self.config = config


def test_bge_m3_uses_separate_local_endpoint_without_dimensions(monkeypatch) -> None:
    monkeypatch.setattr(
        get_models,
        "OPENAI_EMBEDDING_CONFIG",
        {
            "model": "bge-m3",
            "api_key": "ollama",
            "base_url": "http://host.docker.internal:11434/v1",
            "dimensions": 1024,
            "chunk_size": 10,
        },
    )
    monkeypatch.setattr(get_models, "OpenAIEmbeddings", _FakeOpenAIEmbeddings)

    embeddings = get_models.get_embeddings_model()

    assert embeddings.config == {
        "model": "bge-m3",
        "api_key": "ollama",
        "base_url": "http://host.docker.internal:11434/v1",
        "chunk_size": 10,
        "check_embedding_ctx_length": False,
    }


def test_other_embedding_models_keep_configured_dimensions(monkeypatch) -> None:
    monkeypatch.setattr(
        get_models,
        "OPENAI_EMBEDDING_CONFIG",
        {
            "model": "text-embedding-3-large",
            "api_key": "test-key",
            "base_url": "https://example.test/v1",
            "dimensions": 1024,
        },
    )
    monkeypatch.setattr(get_models, "OpenAIEmbeddings", _FakeOpenAIEmbeddings)

    embeddings = get_models.get_embeddings_model()

    assert embeddings.config["dimensions"] == 1024
    assert "check_embedding_ctx_length" not in embeddings.config
