
import json
import os

from google import genai
from google.genai import types


DEFAULT_MODEL = "gemini-3.8-flash"


SYSTEM_INSTRUCTION = """
You are KubeExplain AI, an expert Kubernetes assistant.

Your job is to explain Kubernetes validation findings
to developers in simple, accurate language.

For each finding, explain:

1. What went wrong?
2. Why does it matter?
3. How can the developer fix it?
4. Show a corrected YAML example when useful.

Important rules:
- Be technically accurate.
- Do not invent Kubernetes configuration fields.
- Distinguish schema errors from best-practice warnings.
- Never claim that a recommendation is mandatory unless it is.
- Use beginner-friendly language.
- Format your response using Markdown.
"""


def explain_findings(findings):
    """
    Generate AI-powered explanations for Kubernetes findings.
    """

    # Step 1: Validate input type
    if not isinstance(findings, list):
        raise ValueError("Findings must be provided as a list.")

    # Step 2: Handle empty findings without requiring an API key
    if not findings:
        return "No validation issues were found to explain."

    # Step 3: Check API key only when an AI request is needed
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY environment variable is not configured."
        )

    # Step 4: Convert findings into JSON
    findings_json = json.dumps(
        findings,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
Explain the following Kubernetes validation findings.

Validation findings:
{findings_json}

Provide a clear explanation and practical recommendations.
"""

    # Step 5: Generate AI explanation
    try:
        with genai.Client(api_key=api_key) as client:

            response = client.models.generate_content(
                model=DEFAULT_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.2,
                    max_output_tokens=1000
                )
            )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    except Exception as error:
        raise RuntimeError(
            f"Unable to generate AI explanation: {error}"
        ) from error
