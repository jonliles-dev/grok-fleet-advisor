import json
import os

import pytest

from advisor import summarize, xai

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "samples", "sample_report.json")


class FakeResp:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b


class FakeHttp:
    def __init__(self, resp):
        self.resp, self.calls = resp, []

    def post(self, url, json=None, headers=None, timeout=None):
        self.calls.append((url, json, headers))
        return self.resp


RESPONSES_BODY = {"output": [{"type": "message", "content": [{"type": "output_text", "text": "Mostly ready."}]}]}


def sample():
    with open(SAMPLE) as fh:
        return json.load(fh)


def test_responses_api_request_and_parse(monkeypatch):
    monkeypatch.delenv("XAI_MODEL", raising=False)
    monkeypatch.delenv("XAI_BASE_URL", raising=False)
    monkeypatch.delenv("XAI_API_STYLE", raising=False)
    http = FakeHttp(FakeResp(200, RESPONSES_BODY))
    text = xai.ask("sys", "hello", api_key="k", session=http)
    url, payload, headers = http.calls[0]
    assert text == "Mostly ready."
    assert url == "https://api.x.ai/v1/responses"
    assert payload["model"] == "grok-4.7" and payload["input"][1]["content"] == "hello"
    assert headers["Authorization"] == "Bearer k"


def test_chat_style_and_env_overrides(monkeypatch):
    monkeypatch.setenv("XAI_MODEL", "my-model")
    monkeypatch.setenv("XAI_BASE_URL", "https://example.test/v1/")
    monkeypatch.setenv("XAI_API_STYLE", "chat")
    http = FakeHttp(FakeResp(200, {"choices": [{"message": {"content": " hi "}}]}))
    assert xai.ask("s", "u", api_key="k", session=http) == "hi"
    url, payload, _ = http.calls[0]
    assert url == "https://example.test/v1/chat/completions" and payload["model"] == "my-model"
    assert payload["messages"][0]["role"] == "system"


def test_missing_key_and_http_error(monkeypatch):
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    with pytest.raises(xai.XaiError):
        xai.ask("s", "u", session=FakeHttp(FakeResp(200, RESPONSES_BODY)))
    with pytest.raises(xai.XaiError):
        xai.ask("s", "u", api_key="k", session=FakeHttp(FakeResp(500, {})))


def test_summarize_builds_prompt_from_sample():
    seen = {}

    def fake_ask(system, user, **kw):
        seen["system"], seen["user"] = system, user
        return "summary"

    assert summarize.summarize(sample(), ask=fake_ask) == "summary"
    assert '"target_os": "18.2"' in seen["user"] and "com.example.clinicalapp" in seen["user"]
    assert "never invent" in seen["system"]


def test_rejects_non_report():
    with pytest.raises(ValueError):
        summarize.build_user_prompt({"hello": "world"})


def test_cli_show_prompt_does_not_call_api(capsys):
    from advisor.cli import main

    assert main([SAMPLE, "--show-prompt"]) == 0
    assert "Fleet report" in capsys.readouterr().out
