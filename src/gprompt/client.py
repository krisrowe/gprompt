"""Thin wrapper around google-genai for sending prompts.

Model reference: https://ai.google.dev/gemini-api/docs/models
"""

import sys
import time

DEFAULT_MODEL = "gemini-2.5-pro"

# Known models as of 2026-03-30. Pass any model ID via --model;
# this list is for help text only.
# See https://ai.google.dev/gemini-api/docs/models
KNOWN_MODELS = [
    "gemini-3.1-pro-preview",
    "gemini-3-flash-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]


def send_prompt(prompt, model=None):
    """Send a prompt to the Gemini API. Returns the response text."""
    try:
        from google import genai
    except ImportError:
        print(
            "Error: google-genai is not installed. Run: pip install google-genai",
            file=sys.stderr,
        )
        raise SystemExit(1)

    try:
        client = genai.Client()
    except Exception as e:
        err = str(e).lower()
        if "api_key" in err or "api key" in err or "authenticate" in err:
            print(
                "Error: No API key found. Set GEMINI_API_KEY or GOOGLE_API_KEY "
                "in your environment.\n\n"
                "  export GEMINI_API_KEY=your-key-here",
                file=sys.stderr,
            )
            raise SystemExit(1)
        raise

    model_name = model or DEFAULT_MODEL
    start = time.time()

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
    except Exception as e:
        err = str(e).lower()
        if "api_key" in err or "api key" in err or "authenticate" in err:
            print(
                "Error: API key rejected. Check that GEMINI_API_KEY or "
                "GOOGLE_API_KEY is valid.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        code = getattr(e, "status_code", None) or getattr(e, "code", None)
        if code == 404 and ("not supported" in err or "model" in err):
            print(
                f"Error: Model '{model_name}' is not available.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        if code == 503 or "unavailable" in err:
            print(
                f"Error: Model '{model_name}' is temporarily unavailable "
                f"(high demand). Try again shortly, or use a different model "
                f"with --model.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        raise

    latency = time.time() - start
    return {"text": response.text, "latency": latency, "model": model_name}
