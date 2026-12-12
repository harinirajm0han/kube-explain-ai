
from unittest.mock import MagicMock, patch

import pytest

from ai_explainer import explain_findings


def test_empty_findings_returns_message():
    result = explain_findings([])

    assert "No validation issues" in result


def test_missing_api_key_raises_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        explain_findings([
            {"severity": "ERROR", "message": "Invalid replicas"}
        ])


def test_findings_must_be_a_list():
    with pytest.raises(ValueError, match="list"):
        explain_findings("Invalid input")


@patch("ai_explainer.genai.Client")
def test_gemini_generates_explanation(mock_client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    mock_response = MagicMock()
    mock_response.text = "The replica count must be an integer."

    mock_client.return_value.__enter__.return_value.models.generate_content.return_value = (
        mock_response
    )

    result = explain_findings([
        {
            "severity": "ERROR",
            "message": "Invalid Deployment replica count.",
            "suggestion": "Use a non-negative integer."
        }
    ])

    assert "replica count" in result.lower()
    mock_client.return_value.__enter__.return_value.models.generate_content.assert_called_once()
