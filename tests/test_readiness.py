import pytest
from fastapi.testclient import TestClient

from savanty.cli import create_app


@pytest.mark.parametrize(
    ("keys", "backend"),
    [
        ({"OLLAMA_API_KEY": "x"}, "ollama"),
        ({"OPENAI_API_KEY": "x"}, "openai"),
        ({"OLLAMA_API_KEY": "x", "OPENAI_API_KEY": "y"}, "ollama"),
        ({}, None),
    ],
)
def test_health_and_ready(monkeypatch, keys, backend):
    client = TestClient(create_app())
    for name in ("OLLAMA_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    for name, value in keys.items():
        monkeypatch.setenv(name, value)

    assert client.get("/health").json()["checks"]["llm_backend"] == backend
    assert client.get("/ready").status_code == (200 if backend else 503)
