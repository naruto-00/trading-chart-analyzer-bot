from types import SimpleNamespace

import pytest

from bot import vision
from bot.config import Config


def test_analyze_chart_image_returns_model_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="Bullish trend."))]
    )

    class FakeCompletions:
        def create(self, **kwargs: object) -> SimpleNamespace:
            assert kwargs["model"] == "test-model"
            return response

    class FakeClient:
        def __init__(self, **kwargs: str) -> None:
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(
        vision,
        "load_config",
        lambda: Config("telegram", "openai", openai_model="test-model"),
    )
    monkeypatch.setattr(vision, "OpenAI", FakeClient)
    assert vision.analyze_chart_image(b"chart", "image/png") == "Bullish trend."


def test_analyze_chart_image_handles_api_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeClient:
        def __init__(self, **kwargs: str) -> None:
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    create=self.fail,
                )
            )

        @staticmethod
        def fail(**kwargs: object) -> None:
            raise RuntimeError("API unavailable")

    monkeypatch.setattr(
        vision,
        "load_config",
        lambda: Config("telegram", "openai"),
    )
    monkeypatch.setattr(vision, "OpenAI", FakeClient)
    with pytest.raises(RuntimeError, match="couldn't analyze"):
        vision.analyze_chart_image(b"chart", "image/png")
